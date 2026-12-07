from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_partial_update_preserves_other_fields():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Концерт", "description": "Вечірня програма", "status": "new"},
    ).json()
    item_id = created["id"]

    response = client.patch(f"/items/{item_id}", json={"status": "done"})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Концерт"
    assert data["description"] == "Вечірня програма"
    assert data["status"] == "done"


def test_update_missing_item_returns_404():
    storage.clear()
    response = client.patch("/items/999", json={"title": "Нова назва"})
    assert response.status_code == 404
