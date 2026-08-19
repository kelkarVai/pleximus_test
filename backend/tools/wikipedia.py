import requests

WIKI_SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{}"

def wikipedia_summary(topic: str, timeout: int = 15):
    if not topic or not topic.strip():
        return {"error": "Topic is empty"}

    try:
        url = WIKI_SUMMARY_URL.format(requests.utils.quote(topic.strip()))
        resp = requests.get(url, timeout=timeout)
        if resp.status_code == 404:
            return {"error": f"No Wikipedia page found for '{topic}'"}
        resp.raise_for_status()
        data = resp.json()

        extract = data.get("extract")
        if not extract:
            return {"error": "Empty Wikipedia summary"}

        return {
            "topic": data.get("title", topic),
            "summary": extract,
            "url": data.get("content_urls", {}).get("desktop", {}).get("page", "")
        }
    except requests.Timeout:
        return {"error": "Wikipedia request timeout"}
    except requests.RequestException:
        return {"error": "Wikipedia API error"}
    except Exception:
        return {"error": "Unexpected Wikipedia tool error"}