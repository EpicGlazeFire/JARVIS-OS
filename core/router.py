import datetime
import re

from core.speech import speak
from core.config import load_config
from core.recommender import (
    handle_recommendation,
    handle_preference_memory,
    handle_memory_query,
    handle_clear_memory
)

from core.predictor import (
    handle_prediction,
    handle_web_search
)

from agents.reminders import (
    handle_reminder,
    list_reminders,
    clear_reminders,
    clear_finished_reminders
)

from systems.apps import (
    launch_app,
    open_website
)

from systems.system_controls import (
    volume_up,
    volume_down,
    mute,
    lock_pc,
    sleep_pc,
    shutdown_timer,
    cancel_shutdown,
    screenshot
)

from systems.windows import (
    minimize_window,
    maximize_window,
    close_window,
    switch_app
)

from systems.live_data import get_weather


CONFIG = load_config()

DEFAULT_WEATHER_CITY = CONFIG.get(
    "weather_city",
    "Muskogee, Oklahoma"
)


def clean_weather_city(cmd):
    city = cmd.lower().strip()

    remove_phrases = [
        "what's the weather in",
        "whats the weather in",
        "what s the weather in",
        "what is the weather in",
        "weather in",

        "what's the weather",
        "whats the weather",
        "what s the weather",
        "what is the weather",
        "tell me the weather",
        "weather"
    ]

    for phrase in remove_phrases:
        city = city.replace(phrase, "")

    city = city.strip()

    city = re.sub(
        r"\s+",
        " ",
        city
    )

    if not city:
        city = DEFAULT_WEATHER_CITY

    return city


def is_time_command(cmd):
    time_phrases = [
        "what time is it",
        "what's the time",
        "whats the time",
        "what s the time",
        "tell me the time",
        "current time",
        "time is it"
    ]

    return any(
        phrase in cmd
        for phrase in time_phrases
    )


def is_recommendation_command(cmd):
    phrases = [
        "recommend",
        "recommend me",
        "recommend a",
        "recommend me a",
        "what should i eat",
        "what should i listen to",
        "what song should i listen to",
        "what should i watch",
        "what movie should i watch",
        "what should i do",
        "give me a recommendation",
        "pick me a song",
        "pick a song",
        "pick me a meal",
        "pick a meal",
        "pick a movie"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_preference_memory_command(cmd):
    phrases = [
        "remember i like",
        "remember that i like",
        "remember my favorite",
        "my favorite song is",
        "my favorite songs are",
        "my favorite genre is",
        "my favorite genres are",
        "my favorite food is",
        "i like"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_memory_query(cmd):
    phrases = [
        "what do you remember",
        "what do you know about me",
        "show memory",
        "read memory",
        "what music do i like",
        "what songs do i like",
        "what food do i like",
        "what are my preferences"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_clear_memory_command(cmd):
    phrases = [
        "clear memory",
        "wipe memory",
        "forget everything",
        "delete memory",
        "reset memory"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_reminder_command(cmd):
    phrases = [
        "remind me",
        "set a reminder",
        "set reminder"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_list_reminders_command(cmd):
    phrases = [
        "list reminders",
        "show reminders",
        "what are my reminders",
        "read reminders"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_clear_reminders_command(cmd):
    phrases = [
        "clear reminders",
        "clear reminder",
        "clear remind",
        "delete reminders",
        "delete reminder",
        "remove reminders",
        "remove reminder"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_clear_completed_reminders_command(cmd):
    phrases = [
        "clear completed reminders",
        "clear finished reminders",
        "delete completed reminders"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_prediction_command(cmd):
    phrases = [
        "who will win",
        "who's going to win",
        "whos going to win",
        "who is going to win",
        "who do you think will win",
        "predict",
        "prediction",
        "probability",
        "odds",
        "chance of",
        "likelihood",
        "who won",
        "who beat",
        "winner of",
        "final score",
        "score of",
        "result of",
        "game result",
        "match result",
        "box score"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def is_web_search_command(cmd):
    phrases = [
        "search the web for",
        "search for",
        "look up",
        "google"
    ]

    return any(
        phrase in cmd
        for phrase in phrases
    )


def tell_time():
    current = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"It is {current}")


def tell_date():
    today = datetime.datetime.now().strftime("%B %d, %Y")
    speak(f"Today is {today}")


def extract_minutes(cmd, default=10):
    nums = re.findall(
        r"\d+",
        cmd
    )

    if nums:
        return int(nums[0])

    return default


def route_command(cmd):
    """
    Main command router.
    Return True if handled.
    Return False if AI should answer.
    """

    cmd = cmd.lower().strip()

    # =========================
    # TIME / DATE
    # =========================

    if is_time_command(cmd):
        tell_time()
        return True

    if (
        "what day is it" in cmd
        or "what date is it" in cmd
        or "today's date" in cmd
        or "todays date" in cmd
    ):
        tell_date()
        return True

    # =========================
    # REMINDERS
    # =========================

    if is_clear_completed_reminders_command(cmd):
        clear_finished_reminders()
        return True

    if is_clear_reminders_command(cmd):
        clear_reminders()
        return True

    if is_list_reminders_command(cmd):
        list_reminders()
        return True

    if is_reminder_command(cmd):
        handle_reminder(cmd)
        return True

    # =========================
    # MEMORY
    # =========================

    if is_clear_memory_command(cmd):
        handle_clear_memory(cmd)
        return True

    if is_memory_query(cmd):
        handle_memory_query(cmd)
        return True

    if is_preference_memory_command(cmd):
        handle_preference_memory(cmd)
        return True

    # =========================
    # RECOMMENDATIONS
    # =========================

    if is_recommendation_command(cmd):
        handle_recommendation(cmd)
        return True

    # =========================
    # PREDICTION / RESULTS
    # =========================

    if is_prediction_command(cmd):
        handle_prediction(cmd)
        return True

    # =========================
    # WEB SEARCH
    # =========================

    if is_web_search_command(cmd):
        handle_web_search(cmd)
        return True

    # =========================
    # WEATHER
    # =========================

    if "weather" in cmd:
        city = clean_weather_city(cmd)

        report = get_weather(city)

        speak(report)

        return True

    # =========================
    # WEBSITES
    # =========================

    if "open youtube" in cmd:
        open_website(
            "YouTube",
            "https://youtube.com"
        )
        return True

    if "open google" in cmd:
        open_website(
            "Google",
            "https://google.com"
        )
        return True

    if "open github" in cmd:
        open_website(
            "GitHub",
            "https://github.com"
        )
        return True

    # =========================
    # APPS
    # =========================

    if "open discord" in cmd:
        launch_app("discord")
        return True

    if "open spotify" in cmd:
        launch_app("spotify")
        return True

    if "open steam" in cmd:
        launch_app("steam")
        return True

    # =========================
    # SYSTEM CONTROLS
    # =========================

    if "volume up" in cmd or "turn volume up" in cmd:
        volume_up()
        return True

    if "volume down" in cmd or "turn volume down" in cmd:
        volume_down()
        return True

    if "mute" in cmd:
        mute()
        return True

    if "lock pc" in cmd or "lock computer" in cmd:
        lock_pc()
        return True

    if "sleep pc" in cmd or "sleep computer" in cmd:
        sleep_pc()
        return True

    if "cancel shutdown" in cmd:
        cancel_shutdown()
        return True

    if "shutdown timer" in cmd or "shutdown in" in cmd:
        minutes = extract_minutes(
            cmd,
            default=10
        )

        shutdown_timer(minutes)

        return True

    if "screenshot" in cmd or "take a screenshot" in cmd:
        screenshot()
        return True

    # =========================
    # WINDOW CONTROLS
    # =========================

    if "minimize" in cmd:
        minimize_window()
        return True

    if "maximize" in cmd:
        maximize_window()
        return True

    if "close window" in cmd or "close current window" in cmd:
        close_window()
        return True

    if "switch app" in cmd or "switch window" in cmd:
        switch_app()
        return True

    # =========================
    # TEST COMMANDS
    # =========================

    if "test router" in cmd:
        speak("Router is working.")
        return True

    if "ping" in cmd:
        speak("Pong.")
        return True

    return False