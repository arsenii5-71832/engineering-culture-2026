"""Інтеграційні тести межових сценаріїв для ендпойнтів `/items`."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")
    assert response.status_code == 404


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})
    assert response.status_code == 422


def test_create_item_with_invalid_status_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Подія", "status": "unknown"})
    assert response.status_code == 422


def test_list_items_combines_filter_search_and_sort():
    storage.clear()
    client.post("/items", json={"title": "Ранковий концерт", "status": "new"})
    client.post("/items", json={"title": "Вечірній концерт", "status": "new"})
    client.post("/items", json={"title": "Архівний концерт", "status": "done"})

    response = client.get("/items", params={"status": "new", "q": "концерт", "sort": "-created_at"})
    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Вечірній концерт", "Ранковий концерт"]


def test_create_item_with_too_long_description_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Подія", "description": "a" * 2001})
    assert response.status_code == 422
