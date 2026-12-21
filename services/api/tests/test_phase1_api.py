from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.main import app
from app.models import Base


def make_client() -> TestClient:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_plant_crud_and_archive() -> None:
    client = make_client()
    try:
        create_response = client.post(
            "/api/v1/plants",
            json={"name": "Balcony fern", "description": "North-facing pot"},
        )
        assert create_response.status_code == 201
        plant = create_response.json()
        assert plant["name"] == "Balcony fern"

        update_response = client.patch(
            f"/api/v1/plants/{plant['id']}", json={"species": "Nephrolepis exaltata"}
        )
        assert update_response.status_code == 200
        assert update_response.json()["species"] == "Nephrolepis exaltata"

        archive_response = client.post(f"/api/v1/plants/{plant['id']}/archive")
        assert archive_response.status_code == 200
        assert archive_response.json()["archived_at"] is not None
        assert client.get("/api/v1/plants").json() == []
        archived_list = client.get("/api/v1/plants?include_archived=true")
        assert archived_list.status_code == 200
        assert [item["id"] for item in archived_list.json()] == [plant["id"]]
    finally:
        app.dependency_overrides.clear()


def test_observation_requires_active_plant_and_can_be_updated() -> None:
    client = make_client()
    try:
        plant = client.post("/api/v1/plants", json={"name": "Ginkgo"}).json()
        observed_at = datetime(2026, 12, 21, 8, 30, tzinfo=UTC).isoformat()
        response = client.post(
            "/api/v1/observations",
            json={
                "plant_id": plant["id"],
                "observed_at": observed_at,
                "source": "manual",
                "note": "New leaves visible",
            },
        )
        assert response.status_code == 201
        observation = response.json()

        list_response = client.get(f"/api/v1/observations?plant_id={plant['id']}")
        assert list_response.status_code == 200
        assert [item["id"] for item in list_response.json()] == [observation["id"]]

        update_response = client.patch(
            f"/api/v1/observations/{observation['id']}",
            json={"note": "Two new leaves visible"},
        )
        assert update_response.status_code == 200
        assert update_response.json()["note"] == "Two new leaves visible"

        client.post(f"/api/v1/plants/{plant['id']}/archive")
        rejected = client.post(
            "/api/v1/observations",
            json={"plant_id": plant["id"], "observed_at": observed_at},
        )
        assert rejected.status_code == 404
    finally:
        app.dependency_overrides.clear()
