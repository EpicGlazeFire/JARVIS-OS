import threading
import time

from agents.scheduler import check_due_tasks
from core.state import STATE


def reminder_loop():
    """
    Background loop for checking due reminders.
    """

    while STATE.running:
        try:
            check_due_tasks()

        except Exception as e:
            print("REMINDER ENGINE ERROR:", e)

        time.sleep(5)


def start_agents():
    """
    Starts background agents.
    """

    threading.Thread(
        target=reminder_loop,
        daemon=True
    ).start()

    print("Agent engine online.")