from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_without_key_is_rejected(monkeypatch):
    storage.clear()
    monkeypatch.setenv("INTERNAL_API_KEY", "test-secret-key")

    assert client.get("/summary").status_code == 401
    assert client.get("/summary", headers={"X-Internal-Key": "wrong-key"}).status_code == 401


def test_summary_lists_items(monkeypatch):
    storage.clear()
    monkeypatch.setenv("INTERNAL_API_KEY", "test-secret-key")
    client.post("/items", json={"title": "Перший запис"})

    response = client.get("/summary", headers={"X-Internal-Key": "test-secret-key"})

    assert response.status_code == 200
    assert "Записів: 1" in response.text
    assert "Перший запис" in response.text


def test_summary_returns_503_when_key_not_configured(monkeypatch):
    storage.clear()
    monkeypatch.delenv("INTERNAL_API_KEY", raising=False)

    assert client.get("/summary").status_code == 503
