"""Інтеграційні тести для ендпойнта `DELETE /items/{id}`."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_item_returns_204_and_removes_from_list():
    storage.clear()
    created = client.post("/items", json={"title": "Скасована подія"}).json()
    item_id = created["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == []


def test_delete_missing_or_deleted_item_returns_404():
    storage.clear()
    created = client.post("/items", json={"title": "Тимчасова подія"}).json()
    item_id = created["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404
    assert client.delete("/items/999").status_code == 404
