from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_csv_contains_created_item(monkeypatch, tmp_path: Path):
    storage.clear()
    monkeypatch.setattr("app.reports.EXPORT_DIR", tmp_path)
    client.post("/items", json={"title": "Акустичний концерт"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "Акустичний концерт" in response.text
    assert (tmp_path / "items.csv").is_file()


def test_export_csv_blocks_path_traversal(monkeypatch, tmp_path: Path):
    storage.clear()
    export_dir = tmp_path / "exports"
    outside = tmp_path / "outside.csv"
    monkeypatch.setattr("app.reports.EXPORT_DIR", export_dir)

    resp_relative = client.get("/reports/export.csv", params={"filename": "../outside.csv"})
    resp_absolute = client.get("/reports/export.csv", params={"filename": str(outside)})

    assert resp_relative.status_code == 400
    assert resp_absolute.status_code == 400
    assert not outside.exists()
