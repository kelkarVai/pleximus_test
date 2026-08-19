"""Wikipedia summary tool using the public REST summary endpoint."""

import requests

SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{}"
TIMEOUT_SECONDS = 10


class WikipediaError(Exception):
    pass


def get_summary(topic: str) -> dict:
    if not topic or not str(topic).strip():
        raise WikipediaError("Topic is empty")

    slug = topic.strip().replace(" ", "_")
    try:
        resp = requests.get(SUMMARY_URL.format(slug), timeout=TIMEOUT_SECONDS)
    except requests.Timeout:
        raise WikipediaError("Wikipedia request timed out")
    except requests.RequestException as exc:
        raise WikipediaError(f"Network error while contacting Wikipedia: {exc}")

    if resp.status_code == 404:
        raise WikipediaError(f'No Wikipedia article found for "{topic}"')
    if resp.status_code != 200:
        raise WikipediaError(f"Wikipedia API error: HTTP {resp.status_code}")

    data = resp.json() if resp.content else {}
    extract = data.get("extract")
    if not extract:
        raise WikipediaError(f'Wikipedia returned an empty summary for "{topic}"')

    return {
        "topic": data.get("title", topic),
        "summary": extract,
        "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
    }
