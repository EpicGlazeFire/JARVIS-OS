import re
import time
import datetime

from agents.scheduler import (
    add_task,
    get_pending_tasks,
    clear_all_tasks,
    clear_completed_tasks
)

from core.speech import speak


DAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6
}


# =========================
# NORMALIZE COMMAND
# =========================

def normalize_time_words(command):
    """
    Fixes speech recognition versions of AM/PM.

    Examples:
    7:00 p.m. -> 7:00 pm
    7 p m -> 7 pm
    7 a.m. -> 7 am
    """

    text = command.lower()

    replacements = {
        "a.m.": "am",
        "p.m.": "pm",
        "a. m.": "am",
        "p. m.": "pm",
        "a m": "am",
        "p m": "pm",
        "a.m": "am",
        "p.m": "pm"
    }

    for bad, good in replacements.items():
        text = text.replace(bad, good)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =========================
# TIME HELPERS
# =========================

def parse_clock_time(command, default_hour=9, default_minute=0):
    command = normalize_time_words(command)

    # 3:30 pm / 10:15 am / 7:00 pm
    match = re.search(
        r"at\s+(\d{1,2}):(\d{2})\s*(am|pm)",
        command
    )

    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        meridian = match.group(3)

        if meridian == "pm" and hour != 12:
            hour += 12

        if meridian == "am" and hour == 12:
            hour = 0

        return hour, minute

    # 7 pm / 7am
    match = re.search(
        r"at\s+(\d{1,2})\s*(am|pm)",
        command
    )

    if match:
        hour = int(match.group(1))
        meridian = match.group(2)

        if meridian == "pm" and hour != 12:
            hour += 12

        if meridian == "am" and hour == 12:
            hour = 0

        return hour, 0

    # at 7 / at 15
    match = re.search(
        r"at\s+(\d{1,2})(?!:)",
        command
    )

    if match:
        hour = int(match.group(1))

        # If no AM/PM and 1-7, assume evening.
        if 1 <= hour <= 7:
            hour += 12

        return hour, 0

    return default_hour, default_minute


def next_weekday(target_day, hour=9, minute=0):
    now = datetime.datetime.now()

    days_ahead = target_day - now.weekday()

    if days_ahead <= 0:
        days_ahead += 7

    target = now + datetime.timedelta(
        days=days_ahead
    )

    target = target.replace(
        hour=hour,
        minute=minute,
        second=0,
        microsecond=0
    )

    return target.timestamp()


# =========================
# PARSE DUE TIME
# =========================

def parse_due_time(command):
    command = normalize_time_words(command)

    # in 10 seconds
    match = re.search(
        r"in\s+(\d+)\s+second",
        command
    )

    if match:
        seconds = int(match.group(1))
        return time.time() + seconds

    # in 10 minutes
    match = re.search(
        r"in\s+(\d+)\s+minute",
        command
    )

    if match:
        minutes = int(match.group(1))
        return time.time() + minutes * 60

    # in 2 hours
    match = re.search(
        r"in\s+(\d+)\s+hour",
        command
    )

    if match:
        hours = int(match.group(1))
        return time.time() + hours * 60 * 60

    # in 1 day / 2 days
    match = re.search(
        r"in\s+(\d+)\s+day",
        command
    )

    if match:
        days = int(match.group(1))
        return time.time() + days * 24 * 60 * 60

    # tomorrow at X
    if "tomorrow" in command:
        hour, minute = parse_clock_time(
            command,
            default_hour=9,
            default_minute=0
        )

        target = datetime.datetime.now() + datetime.timedelta(days=1)

        target = target.replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0
        )

        return target.timestamp()

    # tonight at X
    if "tonight" in command:
        hour, minute = parse_clock_time(
            command,
            default_hour=20,
            default_minute=0
        )

        target = datetime.datetime.now().replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0
        )

        if target.timestamp() < time.time():
            target = target + datetime.timedelta(days=1)

        return target.timestamp()

    # next friday at X
    for day_name, day_num in DAYS.items():
        if f"next {day_name}" in command:
            hour, minute = parse_clock_time(
                command,
                default_hour=9,
                default_minute=0
            )

            return next_weekday(
                day_num,
                hour,
                minute
            )

    # every monday at X
    for day_name, day_num in DAYS.items():
        if f"every {day_name}" in command:
            hour, minute = parse_clock_time(
                command,
                default_hour=9,
                default_minute=0
            )

            return next_weekday(
                day_num,
                hour,
                minute
            )

    # at 3 pm today or tomorrow if passed
    if " at " in command:
        hour, minute = parse_clock_time(
            command,
            default_hour=9,
            default_minute=0
        )

        target = datetime.datetime.now().replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0
        )

        if target.timestamp() < time.time():
            target = target + datetime.timedelta(days=1)

        return target.timestamp()

    return None


# =========================
# REPEAT PARSER
# =========================

def parse_repeat(command):
    command = normalize_time_words(command)

    if "every day" in command or "daily" in command:
        return "daily"

    if "every week" in command or "weekly" in command:
        return "weekly"

    for day in DAYS:
        if f"every {day}" in command:
            return "weekly"

    return None


# =========================
# CLEAN REMINDER TEXT
# =========================

def clean_reminder_text(command):
    text = normalize_time_words(command)

    remove_phrases = [
        "jarvis",
        "remind me to",
        "remind me",
        "set a reminder to",
        "set reminder to",
        "set a reminder",
        "set reminder"
    ]

    for phrase in remove_phrases:
        text = text.replace(phrase, "")

    # remove relative time phrases
    text = re.sub(r"in\s+\d+\s+seconds?", "", text)
    text = re.sub(r"in\s+\d+\s+minutes?", "", text)
    text = re.sub(r"in\s+\d+\s+hours?", "", text)
    text = re.sub(r"in\s+\d+\s+days?", "", text)

    # remove date/time words
    text = re.sub(r"tomorrow", "", text)
    text = re.sub(r"tonight", "", text)

    for day in DAYS:
        text = re.sub(f"next {day}", "", text)
        text = re.sub(f"every {day}", "", text)

    text = re.sub(r"every day", "", text)
    text = re.sub(r"daily", "", text)
    text = re.sub(r"weekly", "", text)

    # remove absolute times:
    # at 7:00 pm
    # at 7 pm
    # at 7
    text = re.sub(
        r"at\s+\d{1,2}:\d{2}\s*(am|pm)?",
        "",
        text
    )

    text = re.sub(
        r"at\s+\d{1,2}\s*(am|pm)?",
        "",
        text
    )

    # cleanup leftover am/pm if speech recognition split weirdly
    text = re.sub(r"\b(am|pm)\b", "", text)

    text = re.sub(r"\s+", " ", text)

    text = text.strip(" .,!?")

    if not text:
        text = "Reminder"

    return text


# =========================
# MAIN REMINDER HANDLER
# =========================

def handle_reminder(command):
    command = normalize_time_words(command)

    due_time = parse_due_time(command)

    repeat = parse_repeat(command)

    if repeat and not due_time:
        # Default recurring reminders to tomorrow at 9 AM
        due_time = time.time() + 24 * 60 * 60

    if not due_time:
        speak(
            "I can set that reminder, but I need a time. "
            "Try saying remind me in ten minutes, tomorrow at seven, or every monday at seven."
        )

        return True

    reminder_text = clean_reminder_text(command)

    add_task(
        reminder_text,
        due_time,
        repeat=repeat
    )

    due_dt = datetime.datetime.fromtimestamp(
        due_time
    )

    due_readable = due_dt.strftime(
        "%I:%M %p on %B %d"
    )

    if repeat:
        speak(
            f"Recurring reminder set for {due_readable}. "
            f"I will remind you to {reminder_text}."
        )

    else:
        speak(
            f"Reminder set for {due_readable}. "
            f"I will remind you to {reminder_text}."
        )

    return True


# =========================
# LIST REMINDERS
# =========================

def list_reminders():
    tasks = get_pending_tasks()

    if not tasks:
        speak("You have no pending reminders.")
        return True

    speak(
        f"You have {len(tasks)} pending reminders."
    )

    for task in tasks[:6]:
        text = task.get(
            "text",
            "Reminder"
        )

        due_time = task.get("due_time")

        due = datetime.datetime.fromtimestamp(
            due_time
        ).strftime(
            "%I:%M %p on %B %d"
        )

        repeat = task.get("repeat")

        if repeat:
            speak(
                f"{text}, due at {due}, repeating {repeat}."
            )
        else:
            speak(
                f"{text}, due at {due}."
            )

    return True


# =========================
# CLEAR REMINDERS
# =========================

def clear_reminders():
    clear_all_tasks()

    speak("All reminders cleared.")

    return True


def clear_finished_reminders():
    clear_completed_tasks()

    speak("Completed reminders cleared.")

    return True