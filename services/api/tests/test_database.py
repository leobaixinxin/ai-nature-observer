from unittest.mock import Mock

from pytest import MonkeyPatch
from sqlalchemy.exc import OperationalError

from app.core import database


def test_database_check_reports_connection_failure(monkeypatch: MonkeyPatch) -> None:
    unavailable_engine = Mock()
    unavailable_engine.connect.side_effect = OperationalError("SELECT 1", {}, Exception("offline"))
    monkeypatch.setattr(database, "engine", unavailable_engine)

    assert database.check_database_connection() is False
