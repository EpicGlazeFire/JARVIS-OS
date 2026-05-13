import json
import os
import time
import uuid
import datetime

from core.speech_queue import SPEECH_QUEUE
from core.priorities import HIGH


TASKS_FILE = "data/tasks.json"


# =========================
# FILE HELPERS
# =========================

def ensure_tasks_file():
    if not os.path.exists("data"):
        os.makedirs("data")

    if not os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "w") as f:
            json.dump([], f, indent=4)


def load_tasks():
    ensure_tasks_file()

    try:
        with open(TASKS_FILE, "r") as f:
            return json.load(f)

    except Exception:
        return []


def save_tasks(tasks):
    ensure_tasks_file()

    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=4)


# =========================
# ADD TASK
# =========================

def add_task(text, due_time, repeat=None):
    tasks = load_tasks()

    task = {
        "id": str(uuid.uuid4()),
        "text": text,
        "due_time": due_time,
        "completed": False,
        "repeat": repeat,
        "created_at": time.time()
    }

    tasks.append(task)

    save_tasks(tasks)

    return task


# =========================
# GET TASKS
# =========================

def get_all_tasks():
    return load_tasks()


def get_pending_tasks():
    tasks = load_tasks()

    return [
        task for task in tasks
        if not task.get("completed", False)
    ]


def get_completed_tasks():
    tasks = load_tasks()

    return [
        task for task in tasks
        if task.get("completed", False)
    ]


# =========================
# MARK COMPLETE
# =========================

def mark_complete(task_id):
    tasks = load_tasks()

    for task in tasks:
        if task.get("id") == task_id:
            task["completed"] = True

    save_tasks(tasks)


# =========================
# CLEAR TASKS
# =========================

def clear_all_tasks():
    save_tasks([])


def clear_completed_tasks():
    tasks = load_tasks()

    tasks = [
        task for task in tasks
        if not task.get("completed", False)
    ]

    save_tasks(tasks)


# =========================
# REPEAT HELPERS
# =========================

def next_repeat_time(current_due_time, repeat):
    current = datetime.datetime.fromtimestamp(current_due_time)

    if repeat == "daily":
        return (
            current + datetime.timedelta(days=1)
        ).timestamp()

    if repeat == "weekly":
        return (
            current + datetime.timedelta(days=7)
        ).timestamp()

    return None


# =========================
# CHECK DUE TASKS
# =========================

def check_due_tasks():
    now = time.time()

    tasks = load_tasks()

    changed = False

    for task in tasks:
        if task.get("completed", False):
            continue

        due_time = task.get("due_time", 0)

        if now >= due_time:
            text = task.get(
                "text",
                "You have a reminder."
            )

            SPEECH_QUEUE.add(
                f"Reminder. {text}",
                HIGH
            )

            repeat = task.get("repeat")

            if repeat:
                new_due = next_repeat_time(
                    due_time,
                    repeat
                )

                if new_due:
                    task["due_time"] = new_due
                else:
                    task["completed"] = True

            else:
                task["completed"] = True

            changed = True

    if changed:
        save_tasks(tasks)