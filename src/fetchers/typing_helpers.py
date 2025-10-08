from dataclasses import dataclass

@dataclass
class Item:
    title: str
    url: str
    source: str
    published_at: str | None
    raw_text: str
