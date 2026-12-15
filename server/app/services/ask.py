import logging

import httpx

from ..config import settings
from .summarize import sentences, stem, words

log = logging.getLogger(__name__)
MAX_ARTICLE_CHARS = 12_000
MAX_HISTORY_TURNS = 10


def answer_from_article(question: str, text: str) -> dict:
    q = {stem(w) for w in words(question)}
    scored = [
        (len(q & {stem(w) for w in words(s)}), i, s)
        for i, s in enumerate(sentences(text))
    ]
    need = min(2, len(q))
    hits = sorted(
        (x for x in scored if q and x[0] >= need), key=lambda x: (-x[0], x[1])
    )[:2]
    if not hits:
        return {
            "found": False,
            "answer": "The article doesn't seem to cover that.",
            "mode": "extractive",
        }
    return {
        "found": True,
        "answer": " ".join(s for _, _, s in sorted(hits, key=lambda x: x[1])),
        "mode": "extractive",
    }


async def answer_with_gemini(
    question: str,
    text: str,
    title: str = "",
    history: list[dict] | None = None,
) -> dict:
    """Answer a follow-up question using Gemini API, falling back to extractive mode."""
    if not settings.gemini_api_key:
        return answer_from_article(question, text)

    trimmed_text = text[:MAX_ARTICLE_CHARS]
    system_prompt = (
        "You are a concise, grounded reading assistant for a news aggregator. "
        "Answer ONLY using the article provided below. Do not invent facts or use "
        "outside knowledge. If the article does not cover the question, reply plainly "
        "that the article doesn't seem to cover that.\n\n"
        f"Article Title: {title}\n"
        f"Article Text:\n{trimmed_text}"
    )

    contents: list[dict] = []
    for turn in (history or [])[-MAX_HISTORY_TURNS:]:
        role = "model" if turn.get("role") == "assistant" else "user"
        turn_text = (turn.get("text") or "").strip()
        if turn_text:
            contents.append({"role": role, "parts": [{"text": turn_text}]})
    contents.append({"role": "user", "parts": [{"text": question}]})

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent"
    )
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 400},
    }

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            res = await client.post(
                url,
                headers={"x-goog-api-key": settings.gemini_api_key},
                json=payload,
            )
            res.raise_for_status()
            data = res.json()
        candidates = data.get("candidates") or []
        parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
        answer = "".join(p.get("text", "") for p in parts).strip()
        if answer:
            lowered = answer.lower()
            found = "doesn't seem to cover" not in lowered and "does not cover" not in lowered
            return {"found": found, "answer": answer, "mode": "gemini"}
    except httpx.HTTPStatusError as exc:
        log.warning("Gemini ask failed with HTTP %d", exc.response.status_code)
    except Exception as exc:
        log.warning("Gemini ask failed: %s", type(exc).__name__)

    return answer_from_article(question, text)
