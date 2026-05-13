import requests
import datetime
import re

from core.config import load_config
from core.speech_queue import SPEECH_QUEUE
from core.priorities import NORMAL
from core.state import STATE
from core.hud_stream import HUD_STREAM

from integrations.web_search import (
    web_search,
    summarize_search_results
)

from integrations.sports import (
    search_sports_result,
    looks_like_completed_result,
    is_sports_question
)


OLLAMA_URL = "http://localhost:11434/api/generate"


RESULT_PROMPT = """
You are Jarvis, a careful sports results assistant.

Rules:
- Use only the provided context.
- If the context shows teams and final score, answer with them.
- If the context does not clearly show a result, say you cannot verify it.
- Do not guess.
- Do not invent teams.
- Do not invent scores.
- Keep it short and speakable.
"""


PREDICTION_PROMPT = """
You are Jarvis, a practical forecasting assistant.

Important:
- You are not allowed to say you have a knowledge cutoff.
- You are not allowed to say you cannot access real-time data.
- The user already gave you context from the live search layer.
- Use the provided context only.

Rules:
- You do not know the future.
- Give a probability-style estimate when the event has not happened.
- Do not claim certainty.
- Do not invent teams, odds, sources, or percentages.
- Do not convert vague words like favorite, contender, or power ranking into numeric percentages.
- Only give a percentage if exact odds or implied probabilities appear in the context.
- If exact odds are not provided, say there is not enough odds data for a precise percentage.
- If context is weak, still give a cautious estimate.
- Keep it short and speakable.
- Do not roleplay.
"""


SEARCH_PROMPT = """
You are Jarvis, a web search summarizer.

Rules:
- Use only the provided search context.
- Keep the answer short and useful.
- Do not invent details.
- If the search context is weak, say so.
- Do not include raw URLs unless asked.
"""


def clean_text(text):
    text = str(text).strip()

    text = text.replace("\n", " ")

    bad = [
        "User:",
        "Assistant:",
        "Jarvis:",
        "JARVIS:",
        "---",
        "as an ai",
        "knowledge cutoff",
        "developed by microsoft",
        "cannot access real-time",
        "cannot provide predictions"
    ]

    for b in bad:
        text = re.sub(
            b,
            "",
            text,
            flags=re.IGNORECASE
        )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def trim_to_complete_sentence(text):
    text = text.strip()

    if not text:
        return text

    last_end = max(
        text.rfind("."),
        text.rfind("!"),
        text.rfind("?")
    )

    if last_end > 80:
        return text[:last_end + 1].strip()

    return text


def ask_ollama(prompt, max_tokens=180, temperature=0.15):
    config = load_config()

    model = config.get(
        "ai_model",
        "phi3"
    )

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "top_p": 0.75,
                "num_predict": max_tokens,
                "stop": [
                    "User:",
                    "Assistant:",
                    "Jarvis:",
                    "JARVIS:",
                    "---"
                ]
            }
        },
        timeout=90
    )

    data = response.json()

    return clean_text(
        data.get("response", "")
    )


def normalize_past_event_question(question):
    """
    Converts future-worded questions into result questions
    if we know the event is already past.
    """

    q_lower = question.lower()
    now = datetime.datetime.now()

    super_bowl_2026_date = datetime.datetime(
        2026,
        2,
        8
    )

    if (
        "2026 super bowl" in q_lower
        or "super bowl 2026" in q_lower
        or "super bowl lx" in q_lower
    ):
        if now >= super_bowl_2026_date:
            question = (
                question
                .replace("who is going to win", "who won")
                .replace("who's going to win", "who won")
                .replace("whos going to win", "who won")
                .replace("who will win", "who won")
                .replace("going to win", "won")
                .replace("will win", "won")
            )

    return question


def normalize_future_event_question(question):
    """
    Converts vague future sports wording into better search terms.
    """

    q_lower = question.lower()

    if "next super bowl" in q_lower:
        return "2027 Super Bowl odds favorites contenders NFL"

    if "next nfl championship" in q_lower:
        return "2027 Super Bowl odds favorites contenders NFL"

    return question


def build_prediction_queries(question):
    q = normalize_future_event_question(
        question.strip()
    )

    year = datetime.datetime.now().year

    queries = [
        q,
        f"{q} odds",
        f"{q} betting odds",
        f"{q} contenders",
        f"{q} prediction",
        f"{q} expert picks",
        f"{q} power rankings",
        f"{q} team rankings",
        f"{q} recent performance",
        f"{q} analysis {year}"
    ]

    q_lower = q.lower()

    if "super bowl" in q_lower:
        queries.extend(
            [
                "Super Bowl LXI odds",
                "Super Bowl LXI favorites",
                "NFL Super Bowl futures odds",
                "NFL power rankings Super Bowl contenders",
                "Super Bowl 2027 contenders"
            ]
        )

    return queries


def gather_prediction_context(question):
    items = []
    seen = set()

    for query in build_prediction_queries(question):
        results = web_search(
            query,
            max_results=5
        )

        for result in results:
            title = result.get("title", "").strip()
            snippet = result.get("snippet", "").strip()

            text = f"{title} — {snippet}".strip(" —")

            if not text:
                continue

            key = text.lower()

            if key not in seen:
                seen.add(key)
                items.append(text)

    return items[:16]


def answer_completed_sports_event(question, context_items):
    context = "\n".join(
        f"- {item}" for item in context_items
    )

    prompt = f"""
{RESULT_PROMPT}

Current date:
{datetime.datetime.now().strftime("%B %d, %Y")}

Sports context:
{context}

User question:
{question}

Answer format:
Teams:
Winner:
Score:
Short answer:
"""

    answer = ask_ollama(
        prompt,
        max_tokens=150,
        temperature=0.05
    )

    if not answer:
        return "I could not verify that sports result."

    return trim_to_complete_sentence(answer)


def enforce_prediction_consistency(answer):
    """
    Softens contradictory outputs.

    Example:
    Likely contenders: Rams, Seahawks
    Estimated favorite: Cowboys

    Becomes:
    Possible favorite from context: Cowboys
    """

    text = answer.strip()
    lower = text.lower()

    if (
        "estimated favorite:" in lower
        and "likely contenders:" in lower
    ):
        try:
            contenders_part = text.split(
                "Estimated favorite:"
            )[0]

            favorite_part = (
                text
                .split("Estimated favorite:")[1]
                .split("Estimated probability:")[0]
            )

            contenders_lower = contenders_part.lower()

            favorite_clean = favorite_part.strip().lower()

            favorite_team = (
                favorite_clean
                .replace("based on", "")
                .replace("due to", "")
                .replace("because of", "")
                .split("(")[0]
                .split(",")[0]
                .strip()
            )

            if favorite_team and favorite_team not in contenders_lower:
                text = text.replace(
                    "Estimated favorite:",
                    "Possible favorite from context:"
                )

        except Exception as e:
            print("CONSISTENCY CLEANUP ERROR:", e)

    return text


def estimate_future_event(question, context_items):
    context = "\n".join(
        f"- {item}" for item in context_items
    )

    prompt = f"""
{PREDICTION_PROMPT}

Current date:
{datetime.datetime.now().strftime("%B %d, %Y")}

Live web context:
{context}

User question:
{question}

Your task:
Give a best-effort prediction based only on the context above.
If context is weak, still give a cautious estimate, but do not invent exact percentages.
Do not refuse.
Do not mention knowledge cutoffs.
Do not say you lack real-time data.
Do not claim certainty.

Answer format:
Likely contenders:
Estimated favorite:
Estimated probability: Only give a percentage if exact odds or implied probabilities appear in the context. Otherwise say "not enough odds data for a precise percentage."
Confidence:
Reason:
"""

    answer = ask_ollama(
        prompt,
        max_tokens=230,
        temperature=0.12
    )

    if not answer:
        return "I could not generate a reliable estimate."

    refusal_words = [
        "cannot provide",
        "knowledge cutoff",
        "real-time data",
        "as an ai"
    ]

    if any(word in answer.lower() for word in refusal_words):
        return (
            "Likely contenders: Not enough verified context to list clearly. "
            "Estimated favorite: unclear. "
            "Estimated probability: not enough odds data for a precise percentage. "
            "Confidence: low. "
            "Reason: the available context was too weak for a reliable forecast."
        )

    answer = enforce_prediction_consistency(answer)

    answer = trim_to_complete_sentence(answer)

    return answer


def estimate_prediction(question):
    """
    Main prediction handler.
    """

    try:
        STATE.ai_busy = True
        STATE.set_mode("thinking")
        HUD_STREAM.clear()

        question = normalize_past_event_question(question)

        if is_sports_question(question):
            q_lower = question.lower()

            is_future_prediction = (
                "next" in q_lower
                or "predict" in q_lower
                or "odds" in q_lower
                or "chance" in q_lower
                or "probability" in q_lower
            )

            if not is_future_prediction:
                sports_context = search_sports_result(question)

                if (
                    sports_context
                    and looks_like_completed_result(sports_context)
                ):
                    return answer_completed_sports_event(
                        question,
                        sports_context
                    )

                if sports_context:
                    return estimate_future_event(
                        question,
                        sports_context
                    )

        context_items = gather_prediction_context(question)

        if not context_items:
            return (
                "I could not gather enough current context to make a reliable estimate."
            )

        return estimate_future_event(
            question,
            context_items
        )

    except Exception as e:
        print("PREDICTION ERROR:", e)
        return "Prediction systems are unavailable."

    finally:
        STATE.ai_busy = False

        if not STATE.is_speaking:
            STATE.set_mode("idle")


def handle_prediction(question):
    answer = estimate_prediction(question)

    print("PREDICTION:", answer)

    SPEECH_QUEUE.add(
        answer,
        NORMAL
    )

    return answer


def search_and_summarize(question):
    """
    General search summary.
    """

    try:
        STATE.ai_busy = True
        STATE.set_mode("thinking")
        HUD_STREAM.clear()

        query = (
            question
            .replace("search the web for", "")
            .replace("search for", "")
            .replace("look up", "")
            .replace("google", "")
            .strip()
        )

        if not query:
            query = question

        results = web_search(
            query,
            max_results=6
        )

        context = summarize_search_results(
            results,
            max_items=6
        )

        if not context:
            return "I could not find useful search results."

        prompt = f"""
{SEARCH_PROMPT}

Search query:
{query}

Search context:
{context}

User question:
{question}

Answer:
"""

        answer = ask_ollama(
            prompt,
            max_tokens=170,
            temperature=0.2
        )

        if not answer:
            answer = "I found results, but could not summarize them clearly."

        return trim_to_complete_sentence(answer)

    except Exception as e:
        print("SEARCH SUMMARY ERROR:", e)
        return "Search systems are unavailable."

    finally:
        STATE.ai_busy = False

        if not STATE.is_speaking:
            STATE.set_mode("idle")


def handle_web_search(question):
    answer = search_and_summarize(question)

    print("SEARCH:", answer)

    SPEECH_QUEUE.add(
        answer,
        NORMAL
    )

    return answer