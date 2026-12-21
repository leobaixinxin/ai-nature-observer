from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from app.main import app


def test_health_check_returns_api_status(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr("app.api.v1.health.check_database_connection", lambda: True)
    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "api", "database": "connected"}


def test_health_check_reports_database_unavailable(monkeypatch: MonkeyPatch) -> None:
    monkeypatch.setattr("app.api.v1.health.check_database_connection", lambda: False)
    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["database"] == "unavailable"
