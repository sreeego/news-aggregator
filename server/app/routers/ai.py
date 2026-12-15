from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..db import db
from ..ratelimit import rate_limit
from ..services.ask import answer_with_gemini
from ..services.extract import readable_text
from ..services.summarize import simulate_ai_summary
from .articles import get_article

router = APIRouter(prefix="/articles", tags=["ai"])


class HistoryTurn(BaseModel):
    role: Literal["user", "assistant"]
    text: str = Field(min_length=1, max_length=2000)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=300)
    history: list[HistoryTurn] = Field(default_factory=list, max_length=20)


@router.post(
    "/{article_id}/summary",
    dependencies=[Depends(rate_limit("summary", limit=20, window_seconds=60))],
)
async def summary(article_id: str):
    article = await get_article(article_id)
    if article.get("summary"):
        return {"bullets": article["summary"]}
    text, complete = await readable_text(article)
    bullets = await simulate_ai_summary(article, text)
    if complete:  # don't cache a summary made from a snippet
        await db.articles.update_one(
            {"_id": article["_id"]}, {"$set": {"summary": bullets}}
        )
    return {"bullets": bullets}


@router.post(
    "/{article_id}/ask",
    dependencies=[Depends(rate_limit("ask", limit=30, window_seconds=60))],
)
async def ask(article_id: str, body: Question):
    article = await get_article(article_id)
    text, _ = await readable_text(article)
    return await answer_with_gemini(
        body.question,
        text,
        title=article.get("title", ""),
        history=[turn.model_dump() for turn in body.history],
    )
