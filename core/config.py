import json
import os
import copy


CONFIG_FILE = "data/config.json"
MEMORY_FILE = "data/memory.json"
TASKS_FILE = "data/tasks.json"


DEFAULT_CONFIG = {
    "user_name": "User",
    "assistant_name": "Jarvis",

    "weather_city": "Muskogee, Oklahoma",

    "voice": "en-US-GuyNeural",
    "voice_rate": "+5%",

    "ai_model": "phi3",

    "hud_enabled": True,
    "hud_width": 1280,
    "hud_height": 720,

    "personality": "cinematic",

    "wake_words": [
        "jarvis",
        "hey jarvis"
    ],

    "apps": {
        "discord": "",
        "spotify": "",
        "steam": ""
    },

    "features": {
        "discord_bot": False,
        "hud": True,
        "reminders": True,
        "predictions": True,
        "web_search": True
    }
}


def ensure_data_folder():
    if not os.path.exists("data"):
        os.makedirs("data")


def ensure_json_file(path, default_value):
    ensure_data_folder()

    if not os.path.exists(path):
        with open(path, "w") as f:
            json.dump(default_value, f, indent=4)


def ensure_runtime_files():
    """
    Ensures all user-specific runtime files exist.
    """

    ensure_json_file(
        CONFIG_FILE,
        copy.deepcopy(DEFAULT_CONFIG)
    )

    ensure_json_file(
        MEMORY_FILE,
        {}
    )

    ensure_json_file(
        TASKS_FILE,
        []
    )


def merge_defaults(current, defaults):
    """
    Recursively adds missing default keys without overwriting user values.
    """

    for key, value in defaults.items():

        if key not in current:
            current[key] = value

        elif isinstance(value, dict) and isinstance(current.get(key), dict):
            current[key] = merge_defaults(
                current[key],
                value
            )

    return current


def save_config(config):
    ensure_data_folder()

    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)


def ensure_config_file():
    ensure_runtime_files()


def load_config():
    ensure_config_file()

    try:
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)

    except Exception:
        config = copy.deepcopy(DEFAULT_CONFIG)
        save_config(config)

    config = merge_defaults(
        config,
        copy.deepcopy(DEFAULT_CONFIG)
    )

    save_config(config)

    return config


def get_config_value(key, default=None):
    config = load_config()

    return config.get(key, default)


def set_config_value(key, value):
    config = load_config()

    config[key] = value

    save_config(config)


def get_nested_config(section, key, default=None):
    config = load_config()

    return config.get(section, {}).get(key, default)


def set_nested_config(section, key, value):
    config = load_config()

    if section not in config:
        config[section] = {}

    config[section][key] = value

    save_config(config)


def reset_user_data():
    """
    Clears memory and reminders only.
    Does not reset config.
    """

    ensure_data_folder()

    with open(MEMORY_FILE, "w") as f:
        json.dump({}, f, indent=4)

    with open(TASKS_FILE, "w") as f:
        json.dump([], f, indent=4)


def reset_all_user_files():
    """
    Full reset for sharing/release builds.
    """

    ensure_data_folder()

    with open(CONFIG_FILE, "w") as f:
        json.dump(
            copy.deepcopy(DEFAULT_CONFIG),
            f,
            indent=4
        )

    with open(MEMORY_FILE, "w") as f:
        json.dump({}, f, indent=4)

    with open(TASKS_FILE, "w") as f:
        json.dump([], f, indent=4)