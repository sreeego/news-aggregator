import asyncio
import random
import re
from collections import Counter

STOP = set(
    "a an the and or but of to in on for with at by from as is are was "
    "were be been it its this that these those he she they we you i has "
    "have had will would can could said says not what who when where why "
    "how did does do".split()
)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return list(dict.fromkeys(s.strip() for s in parts if len(s.split()) >= 6))


def stem(word: str) -> str:
    """Lightweight suffix stemmer so simple word forms match (release/released/releasing)."""
    w = word.lower().strip("'")
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    for suffix in ("ing", "ed", "es", "s"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            base = w[: -len(suffix)]
            if suffix == "ing" and len(base) >= 4 and base[-1] == base[-2]:
                base = base[:-1]
            # Keep trailing 'e' consistent: "released" -> "releas" and "release" -> "releas"
            if base.endswith("e") and len(base) > 3:
                base = base[:-1]
            return base
    if w.endswith("e") and len(w) > 3:
        return w[:-1]
    return w


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in STOP]


def three_bullets(article: dict, text: str) -> list[str]:
    sents = sentences(text)
    freq = Counter(words(text))

    def score(i: int) -> float:
        w = words(sents[i])
        if not w:
            return 0
        lead_bonus = 1.2 if i == 0 else 1.0
        return lead_bonus * sum(freq[x] for x in w) / len(w)

    best = sorted(range(len(sents)), key=score, reverse=True)[:3]
    bullets = [sents[i] for i in sorted(best)]  # keep reading order
    fallbacks = [
        article["title"],
        f"Reported by {article['source']} on {article['publishedAt']:%d %b %Y}.",
        "Open the original article for the full story.",
    ]
    for line in fallbacks:
        if len(bullets) >= 3:
            break
        if line not in bullets:
            bullets.append(line)
    return bullets


async def simulate_ai_summary(article: dict, text: str) -> list[str]:
    await asyncio.sleep(random.uniform(0.8, 1.6))
    return three_bullets(article, text)
