import requests
import re

from core.config import load_config
from core.personality import PERSONALITIES
from core.state import STATE


OLLAMA_URL = "http://localhost:11434/api/generate"

CONFIG = load_config()

MODEL = CONFIG.get("ai_model", "phi3")


SYSTEM_RULES = """
Rules:
- Never roleplay.
- Never invent fake user dialogue.
- Never continue the conversation by yourself.
- Never ask and answer your own question.
- Never pretend to physically do things.
- Never claim fictional abilities.
- Keep responses short and useful.
- Maximum 2 short sentences unless asked for detail.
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


def ask_ai(prompt):
    """
    Simple non-streaming AI call.
    """

    try:
        STATE.ai_busy = True
        STATE.set_mode("thinking")

        config = load_config()

        personality_name = config.get("personality", "cinematic")

        personality = PERSONALITIES.get(
            personality_name,
            PERSONALITIES["cinematic"]
        )

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": config.get("ai_model", MODEL),
                "prompt": f"""
{personality}

{SYSTEM_RULES}

User: {prompt}
Jarvis:
""",
                "stream": False,
                "options": {
                    "temperature": 0.25,
                    "top_p": 0.8,
                    "num_predict": 120,
                    "stop": [
                        "User:",
                        "Assistant:",
                        "JARVIS:",
                        "Jarvis:",
                        "---"
                    ]
                }
            },
            timeout=90
        )

        data = response.json()

        answer = data.get(
            "response",
            "I do not know how to answer that."
        )

        return clean_ai_text(answer)

    except Exception as e:
        print("AI ERROR:", e)
        return "AI systems are currently unavailable."

    finally:
        STATE.ai_busy = False

        if not STATE.is_speaking:
            STATE.set_mode("idle")