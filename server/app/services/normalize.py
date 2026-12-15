from datetime import datetime, timedelta, timezone
from hashlib import sha256
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# app category -> provider category
# Note: NewsAPI's "general" endpoint returns US news, not world news, so "global" uses GNews only.
CATEGORIES = {
    "tech": {"gnews": "technology", "newsapi": "technology"},
    "finance": {"gnews": "business", "newsapi": "business"},
    "global": {"gnews": "world"},
    "sports": {"gnews": "sports", "newsapi": "sports"},
}
IMAGE_KEY = {"gnews": "image", "newsapi": "urlToImage"}


def canonical_url(url: str) -> str:
    p = urlsplit(url.strip())
    netloc = p.netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    query = sorted(
        (k, v)
        for k, v in parse_qsl(p.query, keep_blank_values=False)
        if not k.lower().startswith(("utm_", "fbclid", "gclid"))
    )
    return urlunsplit((p.scheme.lower(), netloc, p.path.rstrip("/"), urlencode(query), ""))


def _parse_published_at(raw_value: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def normalize(raw: dict, provider: str) -> dict | None:
    title, url = raw.get("title"), raw.get("url")
    published = raw.get("publishedAt")
    if not title or title == "[Removed]" or not url or not published:
        return None

    parsed = urlsplit(url.strip())
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        return None

    published_at = _parse_published_at(published)
    if published_at is None:
        return None

    # providers append markers such as "[+1234 chars]"
    snippet = re.sub(r"\s*\[\+?\d+ chars\]\s*$", "", raw.get("content") or "")
    return {
        "urlHash": sha256(canonical_url(url).encode()).hexdigest(),
        "url": url.strip(),
        "title": title.strip(),
        "description": (raw.get("description") or "").strip(),
        "snippet": snippet.strip(),
        "imageUrl": raw.get(IMAGE_KEY[provider]),
        "source": (raw.get("source") or {}).get("name") or "Unknown",
        "provider": provider,
        "publishedAt": published_at,
        "expiresAt": datetime.now(timezone.utc) + timedelta(days=30),
    }
