from unittest.mock import Mock

from fastapi.testclient import TestClient
from pytest import MonkeyPatch
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from app.core import database
from app.main import app


def test_database_check_reports_connection_failure(monkeypatch: MonkeyPatch) -> None:
    unavailable_engine = Mock()
    unavailable_engine.connect.side_effect = OperationalError("SELECT 1", {}, Exception("offline"))
    monkeypatch.setattr(database, "engine", unavailable_engine)

    assert database.check_database_connection() is False


def test_plant_list_reports_database_unavailable(monkeypatch: MonkeyPatch, tmp_path) -> None:
    unavailable_url = f"sqlite:///{tmp_path / 'missing' / 'database.sqlite'}"
    unavailable_engine = create_engine(unavailable_url)
    monkeypatch.setattr(database, "engine", unavailable_engine)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=unavailable_engine))

    response = TestClient(app, raise_server_exceptions=False).get("/api/v1/plants")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
