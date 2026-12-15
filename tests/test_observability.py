"""Тести структурованого логування, X-Request-ID та ендпойнта `/metrics`."""

from fastapi.testclient import TestClient

from app.main import app, metrics
from app.storage import storage

client = TestClient(app)


def test_response_contains_request_id_header():
    storage.clear()

    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers.get("X-Request-ID")


def test_metrics_counts_requests_and_excludes_4xx_from_errors():
    storage.clear()
    metrics.reset()

    assert client.get("/health").status_code == 200
    assert client.get("/items/999").status_code == 404

    data = client.get("/metrics").json()
    assert data["requests_total"] == 2
    assert data["errors_total"] == 0
    assert data["status_codes"]["200"] == 1
    assert data["status_codes"]["404"] == 1
    assert isinstance(data["duration_ms_p95"], float)
