from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_case_insensitive():
    storage.clear()
    client.post("/items", json={"title": "Акустичний Концерт у парку"})
    client.post("/items", json={"title": "Виставка живопису"})

    response = client.get("/items", params={"q": "КОНЦЕРТ"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Акустичний Концерт у парку"


def test_search_empty_query_returns_all():
    storage.clear()
    client.post("/items", json={"title": "Подія 1"})
    client.post("/items", json={"title": "Подія 2"})

    response = client.get("/items", params={"q": ""})
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_search_no_match_returns_empty():
    storage.clear()
    client.post("/items", json={"title": "Лекція з дизайну"})

    response = client.get("/items", params={"q": "фестиваль"})
    assert response.status_code == 200
    assert response.json() == []
