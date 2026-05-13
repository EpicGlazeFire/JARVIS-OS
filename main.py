import threading
import time
import os

from core.config import (
    load_config,
    ensure_runtime_files
)

from core.state import STATE
from core.speech import (
    take_command,
    speak,
    stop_speaking
)

from core.router import route_command
from core.assistant_engine import handle_ai_request

from agents.engine import start_agents
from hud.hud import start_hud


ensure_runtime_files()

CONFIG = load_config()

ASSISTANT_NAME = CONFIG.get(
    "assistant_name",
    "Jarvis"
)

WAKE_WORDS = CONFIG.get(
    "wake_words",
    [
        "jarvis",
        "hey jarvis"
    ]
)


def has_wake_word(cmd):
    cmd = cmd.lower().strip()

    return any(
        cmd.startswith(wake.lower().strip())
        for wake in WAKE_WORDS
    )


def clean_command(cmd):
    cmd = cmd.lower().strip()

    sorted_wake_words = sorted(
        WAKE_WORDS,
        key=len,
        reverse=True
    )

    for wake in sorted_wake_words:
        wake = wake.lower().strip()

        if cmd.startswith(wake):
            return cmd.replace(
                wake,
                "",
                1
            ).strip()

    return cmd


def is_stop_command(raw_cmd):
    raw_cmd = raw_cmd.lower().strip()

    stop_phrases = [
        "stop",
        "jarvis stop",
        "hey jarvis stop",
        f"{ASSISTANT_NAME.lower()} stop",
        f"hey {ASSISTANT_NAME.lower()} stop"
    ]

    return raw_cmd in stop_phrases


def jarvis_loop():
    speak("Systems online.")

    while STATE.running:
        raw_cmd = take_command()

        if not raw_cmd:
            continue

        raw_cmd = raw_cmd.lower().strip()

        if is_stop_command(raw_cmd):
            print("CMD: stop")

            stop_speaking()

            continue

        if not has_wake_word(raw_cmd):
            continue

        cmd = clean_command(raw_cmd)

        if not cmd:
            print("CMD: wake")
            speak("Yes?")
            continue

        print("CMD:", cmd)

        if (
            "exit" in cmd
            or "shutdown" in cmd
            or "quit" in cmd
        ):
            speak("Shutting down.")

            STATE.running = False

            time.sleep(1)

            os._exit(0)

        handled = route_command(cmd)

        if not handled:
            handle_ai_request(cmd)

        time.sleep(0.1)


def main():
    features = CONFIG.get("features", {})

    print("==============================")
    print(f" {ASSISTANT_NAME.upper()} STARTING")
    print("==============================")
    print(f"Wake words: {WAKE_WORDS}")
    print(f"Weather city: {CONFIG.get('weather_city')}")
    print(f"AI model: {CONFIG.get('ai_model', 'phi3')}")
    print()

    if CONFIG.get("user_name", "User") == "User":
        print("Tip: run 'py setup_user.py' to personalize this install.")
        print()

    if features.get("reminders", True):
        start_agents()

    threading.Thread(
        target=jarvis_loop,
        daemon=True
    ).start()

    hud_enabled = features.get(
        "hud",
        CONFIG.get("hud_enabled", True)
    )

    if hud_enabled:
        start_hud()

    else:
        print("HUD disabled. Jarvis running in console mode.")

        while STATE.running:
            time.sleep(1)


if __name__ == "__main__":
    main()