from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.providers.mock import MockProvider
from app.api.v1.analyses import get_analysis_service
from app.api.v1.media import get_media_service
from app.core.database import get_db
from app.main import app
from app.models import Base
from app.services.analysis import AnalysisService
from app.services.media import MediaService
from app.storage.images import LocalImageStorage


def image_bytes() -> bytes:
    output = BytesIO()
    Image.new("RGB", (3, 2), "green").save(output, format="PNG")
    return output.getvalue()


@pytest.fixture
def analysis_client(tmp_path):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    storage = LocalImageStorage(tmp_path / "media")

    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_media_service] = lambda: MediaService(storage)
    app.dependency_overrides[get_analysis_service] = lambda: AnalysisService(
        provider=MockProvider(), storage=storage
    )
    try:
        with TestClient(app) as client:
            yield client, storage
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def create_observation(client: TestClient) -> str:
    assert client.post(
        "/api/v1/auth/register",
        json={"username": "analysis_user", "password": "test-password-123"},
    ).status_code == 201
    plant = client.post("/api/v1/plants", json={"name": "Fern"}).json()
    observation = client.post(
        "/api/v1/observations",
        json={"plant_id": plant["id"], "observed_at": "2026-12-21T08:30:00Z"},
    ).json()
    uploaded = client.post(
        f"/api/v1/observations/{observation['id']}/media",
        files={"file": ("leaf.png", image_bytes(), "image/png")},
    )
    assert uploaded.status_code == 201
    return observation["id"]


def test_mock_analysis_persists_structured_result_and_history(analysis_client) -> None:
    client, _ = analysis_client
    observation_id = create_observation(client)
    response = client.post(f"/api/v1/observations/{observation_id}/analyze")
    assert response.status_code == 201
    result = response.json()
    assert result["status"] == "succeeded"
    assert result["provider"] == "mock"
    assert result["prompt_version"] == "plant-observation-v1"
    assert result["result"]["needs_human_review"] is True
    assert result["latency_ms"] is not None

    listed = client.get(f"/api/v1/observations/{observation_id}/analyses")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [result["id"]]
    fetched = client.get(f"/api/v1/analyses/{result['id']}")
    assert fetched.json()["result"] == result["result"]


def test_invalid_provider_output_is_saved_as_failed(analysis_client) -> None:
    client, storage = analysis_client
    observation_id = create_observation(client)
    app.dependency_overrides[get_analysis_service] = lambda: AnalysisService(
        provider=MockProvider(output={"summary": "missing required fields"}), storage=storage
    )
    # The override uses the same default storage only to exercise validation before file access.
    response = client.post(f"/api/v1/observations/{observation_id}/analyze")
    assert response.status_code == 201
    assert response.json()["status"] == "failed"
    assert response.json()["error_code"] == "invalid_output"


def test_analysis_requires_media(analysis_client) -> None:
    client, _ = analysis_client
    assert client.post(
        "/api/v1/auth/register",
        json={"username": "no_media_user", "password": "test-password-123"},
    ).status_code == 201
    plant = client.post("/api/v1/plants", json={"name": "Fern"}).json()
    observation = client.post(
        "/api/v1/observations",
        json={"plant_id": plant["id"], "observed_at": "2026-12-21T08:30:00Z"},
    ).json()
    response = client.post(f"/api/v1/observations/{observation['id']}/analyze")
    assert response.status_code == 400
