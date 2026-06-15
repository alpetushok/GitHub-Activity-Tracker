from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

MOCK_USER = {
    "login": "testuser", "name": "Test User",
    "avatar_url": "https://example.com/avatar.jpg",
    "public_repos": 5, "followers": 10, "following": 3,
}
MOCK_REPOS = [
    {"name": "repo-a", "stargazers_count": 42, "forks_count": 5, "language": "Python", "description": "A repo"},
    {"name": "repo-b", "stargazers_count": 10, "forks_count": 1, "language": "Python", "description": None},
    {"name": "repo-c", "stargazers_count": 3,  "forks_count": 0, "language": "JavaScript", "description": None},
]
MOCK_EVENTS = [
    {"type": "PushEvent",    "repo": {"name": "testuser/repo-a"}, "payload": {"commits": [1, 2]}},
    {"type": "WatchEvent",   "repo": {"name": "someone/cool-lib"}, "payload": {}},
    {"type": "ForkEvent",    "repo": {"name": "someone/other"},   "payload": {}},
]


def _make_response(data, status=200):
    mock = MagicMock()
    mock.status_code = status
    mock.json.return_value = data
    mock.raise_for_status = MagicMock()
    return mock


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_activity_returns_correct_stats():
    responses = [
        _make_response(MOCK_USER),
        _make_response(MOCK_REPOS),
        _make_response(MOCK_EVENTS),
    ]
    with patch("httpx.Client") as mock_client_cls:
        mock_http = MagicMock()
        mock_http.get.side_effect = responses
        mock_http.__enter__ = lambda s: mock_http
        mock_http.__exit__ = MagicMock(return_value=False)
        mock_client_cls.return_value = mock_http

        resp = client.get("/activity/testuser")

    assert resp.status_code == 200
    body = resp.json()
    assert body["username"] == "testuser"
    assert body["total_stars"] == 55        # 42 + 10 + 3
    assert body["top_language"] == "Python"
    assert body["languages"] == {"Python": 2, "JavaScript": 1}
    assert body["top_repos"][0]["name"] == "repo-a"
    assert "Pushed 2 commit(s) to testuser/repo-a" in body["recent_events"]
    assert "Starred someone/cool-lib" in body["recent_events"]


def test_unknown_user_returns_404():
    not_found = _make_response({"message": "Not Found"}, status=404)
    not_found.raise_for_status = MagicMock()
    with patch("httpx.Client") as mock_client_cls:
        mock_http = MagicMock()
        mock_http.get.return_value = not_found
        mock_http.__enter__ = lambda s: mock_http
        mock_http.__exit__ = MagicMock(return_value=False)
        mock_client_cls.return_value = mock_http

        resp = client.get("/activity/nonexistent_user_xyz")

    assert resp.status_code == 404


def test_github_api_error_returns_502():
    with patch("httpx.Client") as mock_client_cls:
        mock_http = MagicMock()
        mock_http.get.side_effect = Exception("Connection error")
        mock_http.__enter__ = lambda s: mock_http
        mock_http.__exit__ = MagicMock(return_value=False)
        mock_client_cls.return_value = mock_http

        resp = client.get("/activity/anyuser")

    assert resp.status_code == 502
