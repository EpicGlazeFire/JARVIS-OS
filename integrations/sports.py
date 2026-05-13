import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}


def is_sports_question(question):
    """
    Detects sports/event style questions.
    """

    q = question.lower()

    sports_words = [
        "super bowl",
        "nfl",
        "nba",
        "mlb",
        "nhl",
        "ufc",
        "fight",
        "game",
        "match",
        "championship",
        "playoffs",
        "world series",
        "stanley cup",
        "finals",
        "score",
        "winner",
        "who won"
    ]

    return any(
        word in q
        for word in sports_words
    )


def search_sports_result(query):
    """
    Searches for sports result-style information.
    """

    searches = [
        query,
        f"{query} final score",
        f"{query} result",
        f"{query} winner",
        f"{query} teams",
        f"{query} box score"
    ]

    all_results = []

    for search in searches:
        try:
            encoded = quote_plus(search)

            url = f"https://www.bing.com/search?q={encoded}"

            response = requests.get(
                url,
                headers=HEADERS,
                timeout=8
            )

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            for item in soup.select("li.b_algo")[:5]:
                title_el = item.find("h2")
                snippet_el = item.find("p")

                title = title_el.get_text(" ", strip=True) if title_el else ""
                snippet = snippet_el.get_text(" ", strip=True) if snippet_el else ""

                text = f"{title} — {snippet}".strip(" —")

                if text and text not in all_results:
                    all_results.append(text)

        except Exception as e:
            print("SPORTS SEARCH ERROR:", e)

    return all_results[:12]


def looks_like_completed_result(context_items):
    """
    Checks whether context looks like an already-completed game/event.
    """

    text = " ".join(context_items).lower()

    result_words = [
        "final score",
        "defeated",
        "beat",
        "won",
        "winner",
        "score",
        "box score",
        "champion",
        "finished",
        "final",
        "clinched"
    ]

    return any(
        word in text
        for word in result_words
    )