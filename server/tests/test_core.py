from datetime import datetime, timedelta, timezone

import pytest

from app.config import PLACEHOLDER_JWT_SECRET, Settings
from app.services.ask import answer_from_article
from app.services.briefing import rank_briefing
from app.services.normalize import CATEGORIES, canonical_url, normalize
from app.services.summarize import three_bullets

ARTICLE = {
    "title": "Title",
    "source": "Wire",
    "publishedAt": datetime(2026, 12, 15, tzinfo=timezone.utc),
}


def test_tracking_parameters_are_ignored():
    assert canonical_url("https://www.A.com/x/?utm_source=y&b=2&a=1&fbclid=z") == (
        "https://a.com/x?a=1&b=2"
    )


def test_removed_articles_are_skipped():
    assert (
        normalize(
            {
                "title": "[Removed]",
                "url": "https://a.com",
                "publishedAt": "2026-12-15T00:00:00Z",
            },
            "newsapi",
        )
        is None
    )


def test_invalid_scheme_and_timestamp_are_skipped():
    assert (
        normalize(
            {
                "title": "Bad URL",
                "url": "javascript:alert(1)",
                "publishedAt": "2026-12-15T00:00:00Z",
            },
            "newsapi",
        )
        is None
    )
    assert (
        normalize(
            {
                "title": "Bad Date",
                "url": "https://example.com/a",
                "publishedAt": "not-a-date",
            },
            "gnews",
        )
        is None
    )


def test_global_category_uses_gnews_only():
    assert "gnews" in CATEGORIES["global"]
    assert "newsapi" not in CATEGORIES["global"]


def test_jwt_secret_validation():
    with pytest.raises(ValueError, match="placeholder"):
        Settings(jwt_secret=PLACEHOLDER_JWT_SECRET)
    with pytest.raises(ValueError, match="32"):
        Settings(jwt_secret="too-short-secret")
    ok = Settings(jwt_secret="a" * 32)
    assert len(ok.jwt_secret) == 32


def test_always_three_bullets():
    assert len(three_bullets(ARTICLE, "")) == 3


def test_ask_admits_when_unsure():
    text = "The company opened a new research lab in Kochi on Monday."
    assert answer_from_article("Who won the cricket match?", text)["found"] is False
    assert "Kochi" in answer_from_article("Where is the new lab?", text)["answer"]


def test_ask_matches_word_forms():
    text = "Engineers released an open benchmark for grid storage batteries today."
    res = answer_from_article("What did engineers release?", text)
    assert res["found"] is True
    assert "benchmark" in res["answer"]


def test_briefing_respects_category_cap_and_affinity():
    now = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
    candidates = [
        {"id": i, "categories": ["tech"], "publishedAt": now - timedelta(hours=i)}
        for i in range(4)
    ] + [
        {"id": "f1", "categories": ["finance"], "publishedAt": now - timedelta(hours=2)},
        {"id": "s1", "categories": ["sports"], "publishedAt": now - timedelta(hours=3)},
    ]
    history = [{"snapshot": {"categories": ["tech"]}}]
    picks = rank_briefing(candidates, history, now, size=4)
    assert len(picks) == 4
    assert sum(1 for p in picks if p["categories"][0] == "tech") == 2


def test_briefing_fills_remaining_slots_when_categories_are_scarce():
    now = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
    candidates = [
        {"id": i, "categories": ["tech"], "publishedAt": now - timedelta(hours=i)}
        for i in range(5)
    ]
    picks = rank_briefing(candidates, [], now, size=5)
    assert len(picks) == 5
