import os, json, math
from datetime import datetime, timezone, timedelta
from dateutil import parser
import yaml
from .utils import url_hash, source_weight, domain
from .fetchers.rss_fetcher import fetch_rss
from .fetchers.hn_fetcher import fetch_hn
from .summarize import textrank_summary

def load_config(path="config/sources.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def recency_boost(published_at: str | None, days_window: int = 2) -> float:
    if not published_at:
        return 0.5
    dt = parser.parse(published_at)
    now = datetime.now(timezone.utc)
    age = (now - dt).total_seconds() / 3600.0  # hours
    # within days_window -> high; decay after
    half_life = days_window * 24 / 2
    return max(0.2, math.exp(-age / half_life))

def hackernews_points_hint(text: str) -> int:
    # crude parse "HN points: N" if present
    if not text: return 0
    import re
    m = re.search(r"HN points:\s*(\d+)", text)
    return int(m.group(1)) if m else 0

def trending_score(item, days_window=2):
    base = 1.0
    rec = recency_boost(item.get("published_at"), days_window)
    src = source_weight(item.get("url", ""))
    hn = 1.0 + min(hackernews_points_hint(item.get("raw_text", "")) / 200.0, 1.0)
    return base * rec * src * hn

def dedupe(items):
    seen = set()
    out = []
    for it in items:
        key = url_hash(it.get("url", "")) or it.get("title", "")
        if key in seen: 
            continue
        seen.add(key)
        out.append(it)
    return out

def collect(days=2, max_items=50):
    cfg = load_config()
    all_items = []
    for rss in cfg.get("rss", []):
        try:
            all_items.extend([i.__dict__ for i in fetch_rss(rss)])
        except Exception as e:
            print(f"RSS error {rss}: {e}")
    hn_cfg = cfg.get("hacker_news", {{}})
    if hn_cfg.get("enabled", False):
        try:
            all_items.extend([i.__dict__ for i in fetch_hn(hn_cfg.get("query","AI"), hn_cfg.get("hits_per_page",20))])
        except Exception as e:
            print(f"HN error: {e}")
    items = dedupe(all_items)
    # score
    for it in items:
        it["score"] = trending_score(it, days_window=days)
    # sort desc
    items.sort(key=lambda x: x.get("score", 0), reverse=True)
    return items

def summarize_items(items, max_items=50):
    summarized = []
    for it in items[:max_items]:
        summary = textrank_summary(it.get("raw_text",""), sentences=3)
        summarized.append({
            **it,
            "summary": summary
        })
    return summarized

def render_markdown(items):
    lines = ["# Trending AI Digest", "", f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", ""]
    for i, it in enumerate(items, 1):
        lines.append(f"## {i}. {it.get('title','').strip()} ")
        lines.append(f"**Source:** {domain(it.get('url',''))} • **Score:** {it.get('score'):.2f} ")
        if it.get('published_at'):
            lines.append(f"**Published:** {it['published_at']}")
        lines.append(f"**Link:** {it.get('url','')}")
        if it.get('summary'):
            lines.append("\n**Summary:** " + it['summary'])
        lines.append("\n---\n")
    return "\n".join(lines)
