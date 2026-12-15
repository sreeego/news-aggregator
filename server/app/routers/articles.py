from base64 import urlsafe_b64decode, urlsafe_b64encode
from datetime import datetime, timezone
from typing import Literal

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query

from ..db import db
from ..services.extract import readable_text

router = APIRouter(prefix="/articles", tags=["articles"])
PUBLIC = (
    "title",
    "description",
    "imageUrl",
    "source",
    "provider",
    "url",
    "categories",
    "publishedAt",
)


def card(a: dict) -> dict:
    return {"id": str(a["_id"]), **{k: a.get(k) for k in PUBLIC}}


def encode_cursor(a: dict) -> str:
    raw = f"{a['publishedAt'].isoformat()}|{a['_id']}"
    return urlsafe_b64encode(raw.encode()).decode()


def decode_cursor(cursor: str) -> tuple[datetime, ObjectId]:
    ts, oid = urlsafe_b64decode(cursor).decode().split("|")
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt, ObjectId(oid)


async def get_article(article_id: str) -> dict:
    if ObjectId.is_valid(article_id):
        if found := await db.articles.find_one({"_id": ObjectId(article_id)}):
            return found
    raise HTTPException(404, "Article not found")


@router.get("")
async def feed(
    category: Literal["all", "tech", "finance", "global", "sports"] = "all",
    cursor: str | None = None,
    limit: int = Query(12, ge=1, le=30),
):
    query = {} if category == "all" else {"categories": category}
    if cursor:
        try:
            ts, oid = decode_cursor(cursor)
        except Exception:
            raise HTTPException(400, "Bad cursor")
        query["$or"] = [
            {"publishedAt": {"$lt": ts}},
            {"publishedAt": ts, "_id": {"$lt": oid}},
        ]
    rows = await (
        db.articles.find(query)
        .sort([("publishedAt", -1), ("_id", -1)])
        .limit(limit + 1)
        .to_list()
    )
    page = rows[:limit]
    return {
        "items": [card(a) for a in page],
        "nextCursor": encode_cursor(page[-1]) if len(rows) > limit else None,
    }


@router.get("/{article_id}")
async def read(article_id: str):
    article = await get_article(article_id)
    text, complete = await readable_text(article)
    return {**card(article), "content": text, "complete": complete}
