from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends

from ..auth import current_user
from ..db import db
from ..services.briefing import rank_briefing
from .articles import card, get_article

router = APIRouter(tags=["library"])
SNAPSHOT = ("title", "url", "imageUrl", "source", "categories", "publishedAt")


async def save(collection, stamp: str, user: str, article_id: str):
    a = await get_article(article_id)
    await collection.update_one(
        {"userId": user, "articleId": a["_id"]},
        {
            "$set": {
                stamp: datetime.now(timezone.utc),
                "snapshot": {k: a.get(k) for k in SNAPSHOT},
            }
        },
        upsert=True,
    )
    # saved articles never expire
    await db.articles.update_one({"_id": a["_id"]}, {"$unset": {"expiresAt": ""}})


async def listing(collection, stamp: str, user: str):
    rows = await (
        collection.find({"userId": user}).sort(stamp, -1).limit(100).to_list()
    )
    return [
        {"id": str(r["articleId"]), **r["snapshot"], stamp: r[stamp]}
        for r in rows
    ]


@router.put("/bookmarks/{article_id}", status_code=204)
async def add_bookmark(article_id: str, user: str = Depends(current_user)):
    await save(db.bookmarks, "savedAt", user, article_id)


@router.delete("/bookmarks/{article_id}", status_code=204)
async def remove_bookmark(article_id: str, user: str = Depends(current_user)):
    if ObjectId.is_valid(article_id):
        await db.bookmarks.delete_one(
            {"userId": user, "articleId": ObjectId(article_id)}
        )


@router.put("/history/{article_id}", status_code=204)
async def add_history(article_id: str, user: str = Depends(current_user)):
    await save(db.history, "readAt", user, article_id)


@router.delete("/history/{article_id}", status_code=204)
async def remove_history_item(article_id: str, user: str = Depends(current_user)):
    if ObjectId.is_valid(article_id):
        await db.history.delete_one(
            {"userId": user, "articleId": ObjectId(article_id)}
        )


@router.delete("/history", status_code=204)
async def clear_history(user: str = Depends(current_user)):
    await db.history.delete_many({"userId": user})


@router.get("/bookmarks")
async def bookmarks(user: str = Depends(current_user)):
    return await listing(db.bookmarks, "savedAt", user)


@router.get("/history")
async def history(user: str = Depends(current_user)):
    return await listing(db.history, "readAt", user)


@router.get("/briefing")
async def briefing(user: str = Depends(current_user)):
    seen = await (
        db.history.find({"userId": user})
        .sort("readAt", -1)
        .limit(50)
        .to_list()
    )
    fresh = await (
        db.articles.find({"_id": {"$nin": [h["articleId"] for h in seen]}})
        .sort("publishedAt", -1)
        .limit(100)
        .to_list()
    )
    picks = rank_briefing(fresh, seen, datetime.now(timezone.utc))
    return [{**card(a), "line": a.get("description") or a["title"]} for a in picks]
