import re, hashlib, tldextract
from datetime import datetime, timezone
from dateutil import parser

def norm_url(url: str) -> str:
    if not url: return ""
    # strip tracking params
    url = re.sub(r"[?&](utm_[^=&]+|fbclid|gclid)=[^&]+", "", url)
    url = url.rstrip("&?")
    return url

def url_hash(url: str) -> str:
    return hashlib.sha256(norm_url(url).encode("utf-8")).hexdigest()[:12]

def parse_date(dt_str):
    try:
        dt = parser.parse(dt_str)
        if not dt.tzinfo:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None

def domain(url: str) -> str:
    ext = tldextract.extract(url or "")
    if not ext.registered_domain:
        return ""
    return ext.registered_domain

SOURCE_WEIGHTS = {
    "openai.com": 1.2,
    "ai.googleblog.com": 1.1,
    "deepmind.com": 1.15,
    "huggingface.co": 1.1,
    "arxiv.org": 1.0,
    "databricks.com": 1.0,
    "microsoft.com": 1.0,
    "stability.ai": 1.0,
    "facebook.com": 1.0,
    "ibm.com": 0.9,
    "machinemaster": 0.8
}

def source_weight(url: str) -> float:
    return SOURCE_WEIGHTS.get(domain(url), 1.0)
