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


def web_search(query, max_results=8):
    """
    Safer web search layer.

    Priority:
    1. Bing normal search
    2. Bing news search
    3. DuckDuckGo fallback

    Returns:
    [
        {
            "title": "...",
            "snippet": "...",
            "link": "..."
        }
    ]
    """

    results = []

    results.extend(
        _bing_search(
            query,
            max_results=max_results
        )
    )

    if len(results) < 3:
        results.extend(
            _bing_news_search(
                query,
                max_results=max_results
            )
        )

    if len(results) < 3:
        results.extend(
            _duckduckgo_html(
                query,
                max_results=max_results
            )
        )

    return _dedupe_results(
        results,
        max_results
    )


def _dedupe_results(results, max_results):
    cleaned = []
    seen = set()

    for item in results:
        title = item.get("title", "").strip()
        snippet = item.get("snippet", "").strip()
        link = item.get("link", "").strip()

        key = (title + snippet).lower()

        if not key:
            continue

        if key in seen:
            continue

        seen.add(key)

        cleaned.append(
            {
                "title": title,
                "snippet": snippet,
                "link": link
            }
        )

    return cleaned[:max_results]


def _bing_search(query, max_results=8):
    try:
        encoded = quote_plus(query)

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

        results = []

        for item in soup.select("li.b_algo")[:max_results]:
            title_el = item.find("h2")
            snippet_el = item.find("p")
            link_el = item.find("a")

            title = title_el.get_text(" ", strip=True) if title_el else ""
            snippet = snippet_el.get_text(" ", strip=True) if snippet_el else ""
            link = link_el.get("href", "") if link_el else ""

            if title or snippet:
                results.append(
                    {
                        "title": title,
                        "snippet": snippet,
                        "link": link
                    }
                )

        return results

    except Exception as e:
        print("BING SEARCH ERROR:", e)
        return []


def _bing_news_search(query, max_results=8):
    try:
        encoded = quote_plus(query)

        url = f"https://www.bing.com/news/search?q={encoded}"

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=8
        )

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        results = []

        for item in soup.select("a.title")[:max_results]:
            title = item.get_text(" ", strip=True)
            link = item.get("href", "")

            if title:
                results.append(
                    {
                        "title": title,
                        "snippet": "",
                        "link": link
                    }
                )

        return results

    except Exception as e:
        print("BING NEWS SEARCH ERROR:", e)
        return []


def _duckduckgo_html(query, max_results=8):
    """
    DuckDuckGo fallback.
    Kept quiet because DuckDuckGo often blocks or times out scrapers.
    """

    try:
        encoded = quote_plus(query)

        url = f"https://html.duckduckgo.com/html/?q={encoded}"

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=6
        )

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        results = []

        for result in soup.select(".result")[:max_results]:
            title_el = result.select_one(".result__title")
            snippet_el = result.select_one(".result__snippet")
            link_el = result.select_one(".result__a")

            title = title_el.get_text(" ", strip=True) if title_el else ""
            snippet = snippet_el.get_text(" ", strip=True) if snippet_el else ""
            link = link_el.get("href", "") if link_el else ""

            if title or snippet:
                results.append(
                    {
                        "title": title,
                        "snippet": snippet,
                        "link": link
                    }
                )

        return results

    except Exception:
        return []


def summarize_search_results(results, max_items=5):
    """
    Converts results into clean context text.
    """

    if not results:
        return ""

    lines = []

    for result in results[:max_items]:
        title = result.get("title", "").strip()
        snippet = result.get("snippet", "").strip()

        if title and snippet:
            lines.append(f"- {title}: {snippet}")

        elif title:
            lines.append(f"- {title}")

    return "\n".join(lines)