import sys
import os
import time

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.speech import speak
from core.speech_queue import SPEECH_QUEUE
from core.priorities import HIGH


speak("This is a normal message.")

speak("This is another normal message.")

SPEECH_QUEUE.add(
    "Warning. High priority interrupt.",
    HIGH
)

# Keep Python alive while speech thread talks.
time.sleep(12)

print("Speech queue test complete.")