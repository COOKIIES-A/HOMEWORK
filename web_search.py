import requests

from config import TAVILY_API_KEY


def search(query: str, max_results: int = 5):
    if not TAVILY_API_KEY:
        return {
            "error": "Web search is unavailable because TAVILY_API_KEY is not configured.",
            "results": [],
        }

    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key": TAVILY_API_KEY,
                "query": query,
                "search_depth": "advanced",
                "max_results": max_results,
                "include_answer": True,
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        return {
            "answer": data.get("answer"),
            "results": [
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                }
                for item in data.get("results", [])
            ],
        }
    except requests.RequestException as exc:
        return {"error": f"Web search failed: {exc}", "results": []}
