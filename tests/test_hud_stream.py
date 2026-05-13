import sys
import os
import threading
import time

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from hud.hud import start_hud
from core.hud_stream import HUD_STREAM
from core.state import STATE


def fake_stream():
    text = (
        "This is a live HUD stream test. "
        "Tokens should appear on the right panel as if Jarvis is thinking. "
        "The orb should change states while this test runs."
    )

    STATE.set_mode("thinking")

    for ch in text:
        HUD_STREAM.add_token(ch)
        time.sleep(0.03)

    HUD_STREAM.finalize()

    STATE.set_mode("speaking")

    time.sleep(2)

    STATE.set_mode("idle")


threading.Thread(
    target=fake_stream,
    daemon=True
).start()

start_hud()