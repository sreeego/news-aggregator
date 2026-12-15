import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

from bson import ObjectId
from fastapi.testclient import TestClient

from app.main import app
from app.ratelimit import reset_rate_limits
from app.services.ask import answer_with_gemini
from app.services.extract import readable_text

client = TestClient(app)


def setup_function():
    reset_rate_limits()


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_protected_routes_require_auth():
    for path in ("/api/auth/me", "/api/bookmarks", "/api/history", "/api/briefing"):
        assert client.get(path).status_code == 401


def test_bad_cursor_returns_400():
    res = client.get("/api/articles?cursor=not-a-valid-cursor")
    assert res.status_code == 400


def test_login_is_rate_limited():
    with patch("app.auth.db") as mock_db:
        mock_db.users.find_one = AsyncMock(return_value=None)
        statuses = [
            client.post(
                "/api/auth/login",
                json={"email": "nobody@example.com", "password": "wrongpassword"},
            ).status_code
            for _ in range(12)
        ]
    assert statuses[:10] == [401] * 10
    assert statuses[10] == 429
    assert statuses[11] == 429


def test_logout_clears_session_cookie():
    res = client.post("/api/auth/logout")
    assert res.status_code == 204


def test_recent_extract_failure_skips_redownload():
    article = {
        "_id": ObjectId(),
        "url": "https://example.com/blocked",
        "description": "Short preview.",
        "snippet": "",
        "extractFailedAt": datetime.now(timezone.utc),
    }
    with patch("app.services.extract.download", new_callable=AsyncMock) as mock_dl:
        text, complete = asyncio.run(readable_text(article))
    mock_dl.assert_not_awaited()
    assert complete is False
    assert text == "Short preview."


def test_ask_gemini_falls_back_without_key():
    with patch("app.services.ask.settings") as mock_settings:
        mock_settings.gemini_api_key = ""
        res = asyncio.run(
            answer_with_gemini(
                "What did engineers release?",
                "Engineers released an open benchmark for grid storage batteries.",
                title="Battery Models",
            )
        )
    assert res["found"] is True
    assert res["mode"] == "extractive"


def test_ask_gemini_sends_multiturn_history_and_header():
    fake_res = MagicMock()
    fake_res.raise_for_status.return_value = None
    fake_res.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": "It uses an MIT license."}]}}
        ]
    }
    mock_post = AsyncMock(return_value=fake_res)

    with (
        patch("app.services.ask.settings") as mock_settings,
        patch("app.services.ask.httpx.AsyncClient") as mock_client_cls,
    ):
        mock_settings.gemini_api_key = "fake-gemini-key"
        mock_settings.gemini_model = "gemini-2.5-flash"
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.post = mock_post

        res = asyncio.run(
            answer_with_gemini(
                "What license is it under?",
                "The benchmark is released under an MIT license.",
                title="Battery Models",
                history=[
                    {"role": "user", "text": "What did engineers release?"},
                    {"role": "assistant", "text": "An open benchmark."},
                ],
            )
        )

    assert res == {
        "found": True,
        "answer": "It uses an MIT license.",
        "mode": "gemini",
    }
    _, kwargs = mock_post.call_args
    assert kwargs["headers"]["x-goog-api-key"] == "fake-gemini-key"
    roles = [c["role"] for c in kwargs["json"]["contents"]]
    assert roles == ["user", "model", "user"]
