import os
import subprocess
import sys
from collections.abc import Generator
from io import BytesIO
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.schema import CreateSchema, DropSchema

from app.api.v1.media import get_media_service
from app.core.database import get_db
from app.main import app
from app.models import AIAnalysis, HumanReview, MediaAsset, Observation, Plant
from app.services.media import MediaService
from app.storage.images import LocalImageStorage

API_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def postgres_schema() -> Generator[tuple[Engine, str], None, None]:
    raw_url = os.environ.get("TEST_DATABASE_URL")
    if not raw_url:
        pytest.skip("Set TEST_DATABASE_URL to run PostgreSQL integration tests")

    url = make_url(raw_url)
    if url.get_backend_name() != "postgresql":
        pytest.fail("TEST_DATABASE_URL must use PostgreSQL")

    schema_name = f"test_{uuid4().hex}"
    admin_engine = create_engine(url, pool_pre_ping=True)
    isolated_url = url.update_query_dict({"options": f"-csearch_path={schema_name}"})
    isolated_engine = create_engine(isolated_url, pool_pre_ping=True)
    schema_created = False

    try:
        with admin_engine.begin() as connection:
            connection.execute(CreateSchema(schema_name))
        schema_created = True

        migration_env = {
            **os.environ,
            "DATABASE_URL": isolated_url.render_as_string(hide_password=False),
        }
        for migration_args in [("upgrade", "head"), ("upgrade", "head"), ("check",)]:
            subprocess.run(
                [sys.executable, "-m", "alembic", "-c", "alembic.ini", *migration_args],
                cwd=API_DIR,
                env=migration_env,
                check=True,
            )

        yield isolated_engine, schema_name
    finally:
        isolated_engine.dispose()
        if schema_created:
            with admin_engine.begin() as connection:
                connection.execute(DropSchema(schema_name, cascade=True))
        admin_engine.dispose()


@pytest.mark.postgres
def test_migrated_postgres_supports_plant_observation_workflow(
    postgres_schema: tuple[Engine, str],
    tmp_path: Path,
) -> None:
    engine, schema_name = postgres_schema
    with engine.connect() as connection:
        assert connection.execute(text("SELECT current_schema()")).scalar_one() == schema_name

    inspector = inspect(engine)
    assert {
        "plants",
        "observations",
        "media_assets",
        "ai_analyses",
        "human_reviews",
    }.issubset(inspector.get_table_names(schema=schema_name))
    analysis_columns = inspector.get_columns("ai_analyses", schema=schema_name)
    result_column = next(column for column in analysis_columns if column["name"] == "result_json")
    assert isinstance(result_column["type"], JSONB)

    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db() -> Generator[Session, None, None]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_media_service] = lambda: MediaService(
        LocalImageStorage(tmp_path / "media")
    )
    try:
        with TestClient(app) as client:
            registration = client.post(
                "/api/v1/auth/register",
                json={"username": "postgres_user", "password": "test-password-123"},
            )
            assert registration.status_code == 201
            plant_response = client.post("/api/v1/plants", json={"name": "Postgres fern"})
            assert plant_response.status_code == 201
            plant_id = plant_response.json()["id"]

            observation_response = client.post(
                "/api/v1/observations",
                json={
                    "plant_id": plant_id,
                    "observed_at": "2026-12-21T08:30:00Z",
                    "note": "New leaves",
                },
            )
            assert observation_response.status_code == 201
            observation_id = observation_response.json()["id"]

            history = client.get(f"/api/v1/observations?plant_id={plant_id}&limit=5")
            assert history.status_code == 200
            assert [row["id"] for row in history.json()] == [observation_id]

            image_buffer = BytesIO()
            Image.new("RGB", (2, 2), "green").save(image_buffer, format="PNG")
            uploaded = client.post(
                f"/api/v1/observations/{observation_id}/media",
                files={"file": ("leaf.png", image_buffer.getvalue(), "image/png")},
            )
            assert uploaded.status_code == 201
            media_id = uploaded.json()["id"]
            with session_factory() as session:
                saved_media = session.get(MediaAsset, UUID(media_id))
                assert saved_media is not None
                assert saved_media.mime_type == "image/png"
                assert saved_media.file_size == len(image_buffer.getvalue())
                assert (saved_media.width, saved_media.height) == (2, 2)
            preview = client.get(f"/api/v1/media/{media_id}/content")
            assert preview.content == image_buffer.getvalue()

            with TestClient(app) as other:
                other_registration = other.post(
                    "/api/v1/auth/register",
                    json={"username": "second_user", "password": "test-password-456"},
                )
                assert other_registration.status_code == 201
                assert other.get(f"/api/v1/plants/{plant_id}").status_code == 404
                assert other.get(f"/api/v1/media/{media_id}/content").status_code == 404

            updated = client.patch(
                f"/api/v1/observations/{observation_id}", json={"note": "Two new leaves"}
            )
            assert updated.status_code == 200

            archived = client.post(f"/api/v1/plants/{plant_id}/archive")
            assert archived.status_code == 200
            assert archived.json()["archived_at"] is not None
            assert client.get("/api/v1/plants").json() == []
            history_after_archive = client.get(f"/api/v1/observations?plant_id={plant_id}")
            assert history_after_archive.json()[0]["note"] == "Two new leaves"
            assert client.delete(f"/api/v1/media/{media_id}").status_code == 204
            assert not list((tmp_path / "media").iterdir())
            with session_factory() as session:
                assert session.get(MediaAsset, UUID(media_id)) is None

        with session_factory() as session:
            assert session.get(Plant, UUID(plant_id)).archived_at is not None
            saved_observation = session.scalars(
                select(Observation).where(Observation.plant_id == UUID(plant_id))
            ).one()
            assert saved_observation.note == "Two new leaves"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.postgres
def test_phase4_migration_and_review_history_on_postgres(
    postgres_schema: tuple[Engine, str],
) -> None:
    engine, schema_name = postgres_schema
    inspector = inspect(engine)
    columns = inspector.get_columns("human_reviews", schema=schema_name)
    assert "reviewer_id" in {column["name"] for column in columns}
    indexes = inspector.get_indexes("human_reviews", schema=schema_name)
    assert "ix_human_reviews_analysis_created" in {index["name"] for index in indexes}

    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db() -> Generator[Session, None, None]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as owner, TestClient(app) as other:
            registered = owner.post(
                "/api/v1/auth/register",
                json={"username": "review_owner", "password": "test-password-123"},
            )
            assert registered.status_code == 201
            owner_id = registered.json()["id"]
            plant = owner.post("/api/v1/plants", json={"name": "Fern"}).json()
            observation = owner.post(
                "/api/v1/observations",
                json={"plant_id": plant["id"], "observed_at": "2026-12-21T08:30:00Z"},
            ).json()
            original = {
                "summary": "A leaf is visible",
                "observed_features": [],
                "hypotheses": [{"label": "Fern", "reason": "Leaf shape", "confidence_score": 0.6}],
                "uncertainties": ["Image is blurry"],
                "suggested_actions": [],
                "needs_human_review": True,
            }
            with session_factory() as session:
                analysis = AIAnalysis(
                    observation_id=UUID(observation["id"]),
                    provider="mock",
                    model_name="mock",
                    prompt_version="v1",
                    status="succeeded",
                    result_json=original,
                )
                session.add(analysis)
                session.commit()
                analysis_id = str(analysis.id)

            path = f"/api/v1/analyses/{analysis_id}/reviews"
            assert (
                owner.post(path, json={"status": "confirmed", "label": "Fern"}).status_code == 201
            )
            correction = owner.post(
                path, json={"status": "corrected", "label": "Oak", "reason": "Leaf margin differs"}
            )
            assert correction.status_code == 201
            assert correction.json()["reviewer_id"] == owner_id
            assert [review["status"] for review in owner.get(path).json()] == [
                "confirmed",
                "corrected",
            ]
            assert owner.get(f"/api/v1/analyses/{analysis_id}").json()["result"] == original
            stats = owner.get("/api/v1/reviews/stats").json()
            assert (stats["reviewed_analyses"], stats["corrected"], stats["correction_events"]) == (
                1,
                1,
                1,
            )

            assert (
                other.post(
                    "/api/v1/auth/register",
                    json={"username": "review_other", "password": "test-password-456"},
                ).status_code
                == 201
            )
            assert other.get(path).status_code == 404
            assert other.post(path, json={"status": "unable_to_determine"}).status_code == 404
            with session_factory() as session:
                assert len(session.scalars(select(HumanReview)).all()) == 2
                saved = session.get(AIAnalysis, UUID(analysis_id))
                assert saved is not None and saved.result_json == original
    finally:
        app.dependency_overrides.clear()
