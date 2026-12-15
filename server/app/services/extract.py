import asyncio
from datetime import datetime, timedelta, timezone
import ipaddress
import socket
from urllib.parse import urljoin, urlsplit

import httpx
import trafilatura

from ..db import db

MAX_BYTES = 2_000_000
EXTRACT_RETRY_HOURS = 6
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; NewsAggregatorBot/1.0; +https://localhost)"
    ),
    "Accept": "text/html,application/xhtml+xml",
}


async def is_public(url: str) -> bool:
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    try:
        infos = await asyncio.get_running_loop().getaddrinfo(p.hostname, None)
    except socket.gaierror:
        return False
    if not infos:
        return False
    for info in infos:
        addr = ipaddress.ip_address(info[4][0])
        if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped:
            addr = addr.ipv4_mapped
        if not addr.is_global:
            return False
    return True


async def download(url: str) -> str | None:
    async with httpx.AsyncClient(
        timeout=10, follow_redirects=False, headers=HEADERS
    ) as client:
        for _ in range(4):
            if not await is_public(url):
                return None
            async with client.stream("GET", url) as res:
                if res.is_redirect:
                    location = res.headers.get("location")
                    if not location:
                        return None
                    url = urljoin(url, location)
                    continue
                if res.status_code != 200:
                    return None
                content_type = res.headers.get("content-type", "").lower()
                if content_type and "html" not in content_type and "text" not in content_type:
                    return None
                body = b""
                async for chunk in res.aiter_bytes():
                    body += chunk
                    if len(body) > MAX_BYTES:
                        return None
                return body.decode(res.encoding or "utf-8", errors="replace")
    return None


async def readable_text(article: dict) -> tuple[str, bool]:
    """Returns (text, is_full_article)."""
    if article.get("fullText"):
        return article["fullText"], True

    failed_at = article.get("extractFailedAt")
    if failed_at and datetime.now(timezone.utc) - failed_at < timedelta(
        hours=EXTRACT_RETRY_HOURS
    ):
        parts = [article.get("description"), article.get("snippet")]
        return "\n\n".join(p for p in parts if p), False

    try:
        html = await download(article["url"])
        text = html and await asyncio.to_thread(
            trafilatura.extract,
            html,
            include_comments=False,
            include_tables=False,
        )
    except Exception:
        text = None
    if text:
        await db.articles.update_one(
            {"_id": article["_id"]},
            {"$set": {"fullText": text}, "$unset": {"extractFailedAt": ""}},
        )
        return text, True
    await db.articles.update_one(
        {"_id": article["_id"]},
        {"$set": {"extractFailedAt": datetime.now(timezone.utc)}},
    )
    parts = [article.get("description"), article.get("snippet")]
    return "\n\n".join(p for p in parts if p), False
