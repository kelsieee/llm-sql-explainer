import pytest
from fastapi.testclient import TestClient

from app import main
from limits import RateLimiter
from schemas import Explanation


def fake_explain(code):
    return Explanation(summary="fake summary", inputs=[], outputs=[], risks=[])


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    monkeypatch.setattr(main, "explain_json", fake_explain)                       # no real API call
    monkeypatch.setattr(main, "limiter", RateLimiter(max_calls=100, window=60))   # fresh limiter each test


client = TestClient(main.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_explain_ok():
    r = client.post("/explain", json={"code": "BEGIN NULL; END;"})
    assert r.status_code == 200
    assert r.json()["summary"] == "fake summary"


def test_empty_is_422():
    r = client.post("/explain", json={"code": "   "})
    assert r.status_code == 422


def test_too_large_is_413():
    r = client.post("/explain", json={"code": "x" * 30_000})
    assert r.status_code == 413


def test_rate_limit_is_429(monkeypatch):
    monkeypatch.setattr(main, "limiter", RateLimiter(max_calls=2, window=60))
    assert client.post("/explain", json={"code": "a"}).status_code == 200
    assert client.post("/explain", json={"code": "a"}).status_code == 200
    assert client.post("/explain", json={"code": "a"}).status_code == 429