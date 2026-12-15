from pymongo import ASCENDING as UP, AsyncMongoClient, DESCENDING as DOWN

from .config import settings

client = AsyncMongoClient(settings.mongo_uri, tz_aware=True)
db = client[settings.mongo_db]


async def create_indexes():
    await db.articles.create_index("urlHash", unique=True)
    await db.articles.create_index([("publishedAt", DOWN), ("_id", DOWN)])
    await db.articles.create_index(
        [("categories", UP), ("publishedAt", DOWN), ("_id", DOWN)]
    )
    await db.articles.create_index("expiresAt", expireAfterSeconds=0)
    await db.users.create_index("email", unique=True)
    for name in ("bookmarks", "history"):
        await db[name].create_index(
            [("userId", UP), ("articleId", UP)], unique=True
        )
