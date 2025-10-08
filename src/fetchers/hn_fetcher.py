import requests, time
from datetime import datetime, timezone
from .typing_helpers import Item

ALGOLIA_ENDPOINT = "https://hn.algolia.com/api/v1/search"

def fetch_hn(query: str, hits_per_page: int = 20):
    params = {
        "query": query,
        "tags": "story",
        "hitsPerPage": hits_per_page,
        "numericFilters": "points>20"
    }
    r = requests.get(ALGOLIA_ENDPOINT, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    items = []
    for h in data.get("hits", []):
        url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
        dt = datetime.fromtimestamp(h.get("created_at_i", 0), tz=timezone.utc)
        items.append(Item(
            title=h.get("title", ""),
            url=url,
            source="hackernews",
            published_at=dt.isoformat(),
            raw_text=f"HN points: {h.get('points',0)}; {h.get('title','')}"
        ))
    return items
