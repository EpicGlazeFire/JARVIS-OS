from core.ai_stream import stream_ai
from core.speech_queue import SPEECH_QUEUE
from core.priorities import NORMAL
from core.state import STATE


def clean_sentence(sentence):
    """
    Prevents weird model leftovers from being spoken.
    """

    bad_parts = [
        "User:",
        "Assistant:",
        "JARVIS:",
        "Jarvis:",
        "Tony Stark",
        "Iron Man",
        "Stark Industries",
        "---"
    ]

    cleaned = sentence.strip()

    for bad in bad_parts:
        cleaned = cleaned.replace(bad, "")

    cleaned = " ".join(cleaned.split())

    return cleaned.strip()


def handle_ai_request(command):
    """
    AI fallback handler.

    Streams AI to HUD/event bus and speaks completed sentence chunks.
    """

    spoken_sentences = []

    def speak_sentence(sentence):
        sentence = clean_sentence(sentence)

        if not sentence:
            return

        if sentence in spoken_sentences:
            return

        spoken_sentences.append(sentence)

        SPEECH_QUEUE.add(
            sentence,
            NORMAL
        )

    try:
        STATE.set_mode("thinking")
        STATE.ai_busy = True

        response = stream_ai(
            command,
            on_sentence=speak_sentence
        )

        if not response:
            SPEECH_QUEUE.add(
                "I could not generate a response.",
                NORMAL
            )

        return response

    except Exception as e:
        print("ASSISTANT ENGINE ERROR:", e)

        SPEECH_QUEUE.add(
            "AI systems encountered an error.",
            NORMAL
        )

        return ""

    finally:
        STATE.ai_busy = False

        if not STATE.is_speaking:
            STATE.set_mode("idle")