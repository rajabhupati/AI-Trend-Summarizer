import feedparser, requests
from bs4 import BeautifulSoup
from datetime import datetime
from .typing_helpers import Item
from ..utils import parse_date, norm_url

def _clean_html(html):
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    # Remove script/style
    for t in soup(["script","style"]):
        t.decompose()
    return soup.get_text(" ", strip=True)

def fetch_rss(url: str):
    parsed = feedparser.parse(url)
    items = []
    for e in parsed.entries:
        title = e.get("title", "").strip()
        link = norm_url(e.get("link", ""))
        summary_html = e.get("summary") or e.get("content", [{}])[0].get("value", "")
        summary = _clean_html(summary_html)
        published = e.get("published") or e.get("updated") or ""
        dt = parse_date(published)
        items.append(Item(
            title=title,
            url=link,
            source=url,
            published_at=dt.isoformat() if dt else None,
            raw_text=summary
        ))
    return items
