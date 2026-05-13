import json
import os

from core.config import (
    DEFAULT_CONFIG,
    save_config,
    ensure_runtime_files
)


def ask(question, default=None):
    if default:
        answer = input(f"{question} [{default}]: ").strip()
        return answer if answer else default

    return input(f"{question}: ").strip()


def ask_yes_no(question, default=True):
    default_text = "Y/n" if default else "y/N"

    answer = input(f"{question} [{default_text}]: ").strip().lower()

    if not answer:
        return default

    return answer in [
        "y",
        "yes",
        "true",
        "1"
    ]


def ensure_data_files():
    if not os.path.exists("data"):
        os.makedirs("data")

    memory_file = "data/memory.json"
    tasks_file = "data/tasks.json"

    if not os.path.exists(memory_file):
        with open(memory_file, "w") as f:
            json.dump({}, f, indent=4)

    if not os.path.exists(tasks_file):
        with open(tasks_file, "w") as f:
            json.dump([], f, indent=4)


def main():
    print("==============================")
    print(" JARVIS FIRST TIME SETUP")
    print("==============================")
    print()

    ensure_runtime_files()

    config = DEFAULT_CONFIG.copy()

    config["user_name"] = ask(
        "What should Jarvis call you?",
        "User"
    )

    config["assistant_name"] = ask(
        "Assistant name",
        "Jarvis"
    )

    wake_word = config["assistant_name"].lower()

    config["wake_words"] = [
        wake_word,
        f"hey {wake_word}"
    ]

    config["weather_city"] = ask(
        "Default weather city",
        "Muskogee, Oklahoma"
    )

    config["voice"] = ask(
        "Edge TTS voice",
        "en-US-GuyNeural"
    )

    config["voice_rate"] = ask(
        "Voice rate",
        "+5%"
    )

    config["ai_model"] = ask(
        "Ollama model",
        "phi3"
    )

    config["hud_enabled"] = ask_yes_no(
        "Enable HUD?",
        True
    )

    config["features"]["hud"] = config["hud_enabled"]

    config["features"]["reminders"] = ask_yes_no(
        "Enable reminders?",
        True
    )

    config["features"]["predictions"] = ask_yes_no(
        "Enable predictions?",
        True
    )

    config["features"]["web_search"] = ask_yes_no(
        "Enable web search?",
        True
    )

    print()
    print("Optional app paths.")
    print("Leave blank if you want Jarvis to use common Windows defaults.")
    print()

    config["apps"]["discord"] = ask(
        "Discord path",
        ""
    )

    config["apps"]["spotify"] = ask(
        "Spotify path",
        ""
    )

    config["apps"]["steam"] = ask(
        "Steam path",
        ""
    )

    ensure_data_files()

    save_config(config)

    print()
    print("Setup complete.")
    print()
    print("Next run:")
    print("py main.py")


if __name__ == "__main__":
    main()