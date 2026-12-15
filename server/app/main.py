from contextlib import asynccontextmanager
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI

from . import auth
from .config import settings
from .db import client, create_indexes
from .routers import ai, articles, library
from .services.ingest import ingest_all


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_indexes()
    scheduler = None
    if settings.providers:
        scheduler = AsyncIOScheduler()
        scheduler.add_job(
            ingest_all,
            "interval",
            hours=2,
            next_run_time=datetime.now(timezone.utc),
        )
        scheduler.start()
    try:
        yield
    finally:
        if scheduler:
            scheduler.shutdown(wait=False)
        await client.close()


app = FastAPI(title="News Aggregator API", lifespan=lifespan)


@app.get("/api/health", tags=["meta"])
async def health():
    return {"status": "ok"}


for module in (auth, articles, library, ai):
    app.include_router(module.router, prefix="/api")
