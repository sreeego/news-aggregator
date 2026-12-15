from fastapi import APIRouter
from pydantic import BaseModel, Field

from ..db import db
from ..services.ask import answer_from_article
from ..services.extract import readable_text
from ..services.summarize import simulate_ai_summary
from .articles import get_article

router = APIRouter(prefix="/articles", tags=["ai"])


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=300)


@router.post("/{article_id}/summary")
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


@router.post("/{article_id}/ask")
async def ask(article_id: str, body: Question):
    article = await get_article(article_id)
    text, _ = await readable_text(article)
    return answer_from_article(body.question, text)
