import requests
import json
import re

from core.config import load_config
from core.personality import PERSONALITIES
from core.event_bus import EVENT_BUS
from core.hud_stream import HUD_STREAM
from core.state import STATE


OLLAMA_URL = "http://localhost:11434/api/generate"


SYSTEM_RULES = """
Rules:
- Never roleplay.
- Never invent fake user dialogue.
- Never continue the conversation by yourself.
- Never ask and answer your own question.
- Never pretend to physically do things.
- Never claim fictional abilities.
- You are not Tony Stark's assistant.
- You are not in the Iron Man universe.
- Keep responses short and useful.
- Maximum 3 short sentences unless asked for detail.
"""


def clean_ai_text(text):
    text = text.strip()

    bad_patterns = [
        r"User:.*",
        r"Assistant:.*",
        r"JARVIS:.*",
        r"Jarvis:.*",
        r"---.*",
        r"Tony Stark.*",
        r"Iron Man.*",
        r"Stark Industries.*"
    ]

    for pattern in bad_patterns:
        text = re.sub(
            pattern,
            "",
            text,
            flags=re.IGNORECASE
        )

    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def should_finish_sentence(buffer):
    """
    Detects whether a sentence chunk is ready to speak.
    """

    buffer = buffer.strip()

    if not buffer:
        return False

    return (
        buffer.endswith(".")
        or buffer.endswith("!")
        or buffer.endswith("?")
    )


def stream_ai(prompt, on_token=None, on_sentence=None):
    """
    Streams AI response from Ollama.

    on_token(token):
        called for every token

    on_sentence(sentence):
        called when a sentence is completed
    """

    try:
        STATE.ai_busy = True
        STATE.set_mode("thinking")

        HUD_STREAM.clear()

        config = load_config()

        personality_name = config.get("personality", "cinematic")

        personality = PERSONALITIES.get(
            personality_name,
            PERSONALITIES["cinematic"]
        )

        model = config.get("ai_model", "phi3")

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": f"""
{personality}

{SYSTEM_RULES}

User: {prompt}
Jarvis:
""",
                "stream": True,
                "options": {
                    "temperature": 0.25,
                    "top_p": 0.8,
                    "num_predict": 140,
                    "stop": [
                        "User:",
                        "Assistant:",
                        "JARVIS:",
                        "Jarvis:",
                        "---"
                    ]
                }
            },
            stream=True,
            timeout=120
        )

        full_response = ""
        sentence_buffer = ""

        for line in response.iter_lines():

            if not line:
                continue

            try:
                data = json.loads(
                    line.decode("utf-8")
                )

                token = data.get("response", "")

                if not token:
                    continue

                full_response += token
                sentence_buffer += token

                HUD_STREAM.add_token(token)

                EVENT_BUS.emit(
                    "ai_token",
                    token
                )

                if on_token:
                    on_token(token)

                if should_finish_sentence(sentence_buffer):
                    sentence = clean_ai_text(sentence_buffer)

                    if sentence:
                        EVENT_BUS.emit(
                            "ai_sentence",
                            sentence
                        )

                        if on_sentence:
                            on_sentence(sentence)

                    sentence_buffer = ""

            except Exception as e:
                print("STREAM PARSE ERROR:", e)

        leftover = clean_ai_text(sentence_buffer)

        if leftover:
            EVENT_BUS.emit(
                "ai_sentence",
                leftover
            )

            if on_sentence:
                on_sentence(leftover)

        final = clean_ai_text(full_response)

        HUD_STREAM.finalize()

        EVENT_BUS.emit(
            "ai_complete",
            final
        )

        return final

    except Exception as e:
        print("STREAM AI ERROR:", e)
        return "AI stream failed."

    finally:
        STATE.ai_busy = False

        if not STATE.is_speaking:
            STATE.set_mode("idle")