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

from core.recommender import (
    handle_preference_memory,
    handle_recommendation,
    handle_memory_query
)


handle_preference_memory(
    "remember i like emotional pop and sad love songs"
)

time.sleep(2)

handle_preference_memory(
    "remember i like hate you the least by kyle hume"
)

time.sleep(2)

handle_preference_memory(
    "remember i like confess by alex white"
)

time.sleep(2)

handle_memory_query(
    "what music do i like"
)

time.sleep(4)

handle_recommendation(
    "recommend me a song"
)

time.sleep(15)

print("Recommender test complete.")