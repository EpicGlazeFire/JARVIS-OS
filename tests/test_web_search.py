import sys
import os

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from integrations.web_search import (
    web_search,
    summarize_search_results
)


queries = [
    "bee hive inspection checklist beginner",
    "2027 Super Bowl odds favorites",
    "Oklahoma weather today"
]


for query in queries:
    print("\n==============================")
    print("QUERY:", query)
    print("==============================")

    results = web_search(
        query,
        max_results=5
    )

    if not results:
        print("NO RESULTS")
        continue

    for i, result in enumerate(results, 1):
        print()
        print(f"RESULT {i}")
        print("TITLE:", result.get("title"))
        print("SNIPPET:", result.get("snippet"))
        print("LINK:", result.get("link"))

    print()
    print("SUMMARY CONTEXT:")
    print(
        summarize_search_results(results)
    )