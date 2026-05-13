import os
import subprocess
import webbrowser

from core.speech import speak
from core.config import load_config


def get_app_paths():
    """
    Loads app paths from config.
    Falls back to common Windows paths.
    """

    config = load_config()

    configured = config.get("apps", {})

    default_paths = {
        "discord": os.path.join(
            os.getenv("LOCALAPPDATA", ""),
            "Discord",
            "Update.exe"
        ),

        "spotify": os.path.join(
            os.getenv("APPDATA", ""),
            "Spotify",
            "Spotify.exe"
        ),

        "steam": r"C:\Program Files (x86)\Steam\Steam.exe"
    }

    apps = {}

    for app, default_path in default_paths.items():

        custom_path = configured.get(app, "")

        apps[app] = custom_path if custom_path else default_path

    return apps


def launch_app(name):
    """
    Launches app by name.
    """

    name = name.lower().strip()

    apps = get_app_paths()

    app_path = apps.get(name)

    if not app_path:
        speak(f"I do not have a path configured for {name}.")
        return False

    try:
        if name == "discord" and app_path.lower().endswith("update.exe"):

            subprocess.Popen(
                [
                    app_path,
                    "--processStart",
                    "Discord.exe"
                ]
            )

        else:

            subprocess.Popen(app_path)

        speak(f"Opening {name}")

        return True

    except Exception as e:

        print("APP ERROR:", e)

        speak(f"I could not open {name}. Check the app path in config.")

        return False


def open_website(name, url):
    """
    Opens a website and speaks confirmation.
    """

    try:
        webbrowser.open(url)

        speak(f"Opening {name}")

        return True

    except Exception as e:

        print("WEBSITE ERROR:", e)

        speak(f"I could not open {name}")

        return False