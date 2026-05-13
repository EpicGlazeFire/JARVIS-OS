import sys
import os

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.ai import ask_ai


print("Testing basic AI...")
response = ask_ai("What are you capable of?")

print()
print("RESPONSE:")
print(response)