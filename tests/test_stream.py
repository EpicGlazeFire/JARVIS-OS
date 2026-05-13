import sys
import os

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.ai_stream import stream_ai
from core.event_bus import EVENT_BUS


def show_token(token):
    print(token, end="", flush=True)


def show_done(full):
    print("\n\nAI STREAM COMPLETE")
    print("FULL RESPONSE:")
    print(full)


EVENT_BUS.subscribe(
    "ai_token",
    show_token
)

EVENT_BUS.subscribe(
    "ai_complete",
    show_done
)


stream_ai("Tell me three things you can do.")