import sys
import os
import time

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agents.reminders import (
    handle_reminder,
    list_reminders,
    clear_reminders
)

from agents.engine import start_agents
from core.state import STATE


print("Clearing old reminders...")
clear_reminders()

time.sleep(2)

print("Starting agents...")
start_agents()

print("Adding test reminders...")
handle_reminder(
    "remind me to check the hive in 10 seconds"
)

time.sleep(2)

handle_reminder(
    "remind me to take trash out tomorrow at 7 pm"
)

time.sleep(2)

handle_reminder(
    "remind me to check filters next friday at 5 pm"
)

time.sleep(2)

handle_reminder(
    "remind me to check the hive every monday at 7 am"
)

time.sleep(2)

print("Listing reminders...")
list_reminders()

print("Waiting for quick reminder...")

time.sleep(16)

STATE.running = False

print("Reminder test complete.")