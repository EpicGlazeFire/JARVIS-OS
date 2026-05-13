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

from core.predictor import (
    estimate_prediction,
    search_and_summarize
)


questions = [
    "who won the 2026 super bowl",
    "predict who will win the next super bowl",
    "what are the odds of the chiefs winning the super bowl"
]


for question in questions:
    print("\nQUESTION:", question)
    print(
        estimate_prediction(question)
    )
    time.sleep(2)


print("\nWEB SEARCH SUMMARY TEST:")
print(
    search_and_summarize(
        "search the web for beginner bee hive inspection checklist"
    )
)