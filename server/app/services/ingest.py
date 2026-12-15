import logging

import httpx
from pymongo import UpdateOne

from ..config import settings
from ..db import db
from .normalize import CATEGORIES, normalize

log = logging.getLogger(__name__)


def _provider_key(provider: str) -> str:
    if provider == "gnews":
        return settings.gnews_key
    if provider == "newsapi":
        return settings.newsapi_key
    return ""


async def fetch(client: httpx.AsyncClient, provider: str, category: str):
    name = CATEGORIES[category][provider]
    if provider == "gnews":
        res = await client.get(
            "https://gnews.io/api/v4/top-headlines",
            params={
                "category": name,
                "lang": "en",
                "max": 10,
                "apikey": settings.gnews_key,
            },
        )
    elif provider == "newsapi":
        res = await client.get(
            "https://newsapi.org/v2/top-headlines",
            params={"category": name, "country": "us", "pageSize": 100},
            headers={"X-Api-Key": settings.newsapi_key},
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}")
    res.raise_for_status()
    return res.json().get("articles", [])


async def ingest_all():
    if not settings.providers:
        log.info("No providers configured; skipping ingestion.")
        return

    async with httpx.AsyncClient(timeout=15) as client:
        for provider in settings.providers:
            if not _provider_key(provider):
                log.warning("Skipping provider '%s': missing API key.", provider)
                continue
            for category in CATEGORIES:
                try:
                    raw = await fetch(client, provider, category)
                    ops = [
                        UpdateOne(
                            {"urlHash": doc["urlHash"]},
                            {
                                "$setOnInsert": doc,
                                "$addToSet": {"categories": category},
                            },
                            upsert=True,
                        )
                        for item in raw
                        if (doc := normalize(item, provider))
                    ]
                    if ops:
                        await db.articles.bulk_write(ops, ordered=False)
                except Exception as exc:  # one failure must not stop the rest
                    # log the type only: request URLs can contain the API key
                    log.warning(
                        "%s/%s failed: %s", provider, category, type(exc).__name__
                    )
