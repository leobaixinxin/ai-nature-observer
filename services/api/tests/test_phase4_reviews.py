from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.main import app
from app.models import AIAnalysis, Base, HumanReview
from app.repositories.reviews import ReviewRepository
from app.services.reviews import ReviewService


@pytest.fixture
def review_client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            yield client, factory
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def register(client: TestClient, name: str) -> None:
    assert (
        client.post(
            "/api/v1/auth/register", json={"username": name, "password": "test-password-123"}
        ).status_code
        == 201
    )


def make_analysis(client: TestClient, factory, *, status: str = "succeeded") -> str:
    plant = client.post("/api/v1/plants", json={"name": "Fern"}).json()
    observation = client.post(
        "/api/v1/observations",
        json={"plant_id": plant["id"], "observed_at": "2026-12-21T08:30:00Z"},
    ).json()
    with factory() as session:
        analysis = AIAnalysis(
            observation_id=UUID(observation["id"]),
            provider="mock",
            model_name="mock",
            prompt_version="v1",
            status=status,
            result_json={
                "summary": "A leaf is visible",
                "observed_features": [],
                "hypotheses": [{"label": "Fern", "reason": "Leaf shape", "confidence_score": 0.6}],
                "uncertainties": ["Image is blurry"],
                "suggested_actions": [],
                "needs_human_review": True,
            }
            if status == "succeeded"
            else {},
        )
        session.add(analysis)
        session.commit()
        return str(analysis.id)


def test_reviews_are_append_only_and_stats_use_latest_decision(review_client) -> None:
    client, factory = review_client
    register(client, "review_owner")
    analysis_id = make_analysis(client, factory)
    path = f"/api/v1/analyses/{analysis_id}/reviews"

    confirmed = client.post(path, json={"status": "confirmed", "label": "Fern"})
    assert confirmed.status_code == 201
    corrected = client.post(
        path, json={"status": "corrected", "label": "Oak", "reason": "Leaf margins differ"}
    )
    assert corrected.status_code == 201
    assert corrected.json()["reviewer_id"]
    assert corrected.json()["corrected_result"] == {"label": "Oak"}
    assert [item["status"] for item in client.get(path).json()] == ["confirmed", "corrected"]
    assert (
        client.get(f"/api/v1/analyses/{analysis_id}").json()["result"]["hypotheses"][0]["label"]
        == "Fern"
    )
    assert client.get("/api/v1/reviews/stats").json() == {
        "reviewed_analyses": 1,
        "confirmed": 0,
        "corrected": 1,
        "rejected": 0,
        "unable_to_determine": 0,
        "correction_events": 1,
    }
    with factory() as session:
        assert len(session.scalars(select(HumanReview)).all()) == 2


def test_review_validation_and_failed_analysis(review_client) -> None:
    client, factory = review_client
    register(client, "review_validation")
    analysis_id = make_analysis(client, factory)
    path = f"/api/v1/analyses/{analysis_id}/reviews"
    assert client.post(path, json={"status": "confirmed", "label": "Oak"}).status_code == 422
    assert client.post(path, json={"status": "corrected", "label": "Oak"}).status_code == 422
    assert (
        client.post(
            path, json={"status": "corrected", "label": "   ", "reason": "Reason"}
        ).status_code
        == 422
    )
    assert (
        client.post(path, json={"status": "rejected", "reason": "Wrong image"}).status_code == 201
    )
    assert client.post(path, json={"status": "unable_to_determine"}).status_code == 201
    failed_id = make_analysis(client, factory, status="failed")
    assert (
        client.post(
            f"/api/v1/analyses/{failed_id}/reviews", json={"status": "unable_to_determine"}
        ).status_code
        == 409
    )


def test_review_access_follows_analysis_owner(review_client) -> None:
    client, factory = review_client
    register(client, "first_reviewer")
    analysis_id = make_analysis(client, factory)
    client.post("/api/v1/auth/logout")
    register(client, "second_reviewer")
    path = f"/api/v1/analyses/{analysis_id}/reviews"
    assert client.get(path).status_code == 404
    assert client.post(path, json={"status": "unable_to_determine"}).status_code == 404
    assert client.get("/api/v1/reviews/stats").json()["reviewed_analyses"] == 0


def test_review_stats_counts_latest_state_and_all_correction_events() -> None:
    first, second = UUID(int=1), UUID(int=2)

    class StubReviews(ReviewRepository):
        def list_for_owner(self, session, owner_id):
            return [
                SimpleNamespace(analysis_id=first, status="corrected"),
                SimpleNamespace(analysis_id=second, status="rejected"),
                SimpleNamespace(analysis_id=first, status="confirmed"),
            ]

    result = ReviewService(reviews=StubReviews()).stats(None, UUID(int=3))
    assert result.reviewed_analyses == 2
    assert result.confirmed == 1
    assert result.rejected == 1
    assert result.corrected == 0
    assert result.correction_events == 1
