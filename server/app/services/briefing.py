from collections import Counter
from datetime import datetime


def rank_briefing(candidates: list, history: list, now: datetime, size: int = 5):
    counts = Counter(
        c for h in history for c in h["snapshot"].get("categories") or []
    )
    total = sum(counts.values()) or 1

    def score(a):
        affinity = max(
            (counts[c] / total for c in a.get("categories") or []), default=0
        )
        age_hours = max(0.0, (now - a["publishedAt"]).total_seconds() / 3600)
        return (0.25 + affinity) * 0.5 ** (age_hours / 24)  # 24 h half-life

    ranked = sorted(candidates, key=score, reverse=True)
    picks, overflow, used = [], [], Counter()

    for a in ranked:
        main = (a.get("categories") or ["other"])[0]
        if used[main] < 2:
            picks.append(a)
            used[main] += 1
            if len(picks) == size:
                return picks
        else:
            overflow.append(a)

    # Fill any remaining slots if fewer than `size` diverse articles exist
    for a in overflow:
        if len(picks) >= size:
            break
        picks.append(a)
    return picks
