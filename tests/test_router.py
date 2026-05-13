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

from core.router import route_command


commands = [
    "what time is it",
    "what date is it",
    "weather",
    "weather in tulsa",
    "open google",
    "ping",
    "test router"
]


for cmd in commands:
    print("\nCMD:", cmd)
    handled = route_command(cmd)
    print("HANDLED:", handled)
    time.sleep(2)