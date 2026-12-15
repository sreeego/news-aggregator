from .summarize import sentences, words


def answer_from_article(question: str, text: str) -> dict:
    q = set(words(question))
    scored = [
        (len(q & set(words(s))), i, s) for i, s in enumerate(sentences(text))
    ]
    need = min(2, len(q))
    hits = sorted(
        (x for x in scored if q and x[0] >= need), key=lambda x: (-x[0], x[1])
    )[:2]
    if not hits:
        return {
            "found": False,
            "answer": "The article doesn't seem to cover that.",
        }
    return {
        "found": True,
        "answer": " ".join(s for _, _, s in sorted(hits, key=lambda x: x[1])),
    }
