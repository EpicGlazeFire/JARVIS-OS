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

from core.assistant_engine import handle_ai_request


handle_ai_request(
    "Tell me three things you can do as Jarvis."
)

# Keep Python alive while speech queue talks.
time.sleep(25)

print("Stream speech test complete.")