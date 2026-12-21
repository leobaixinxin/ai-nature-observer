from io import BytesIO
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.media import get_media_service
from app.core.database import get_db
from app.main import app
from app.models import Base, MediaAsset, Plant
from app.services.image_validation import MAX_IMAGE_BYTES, validate_image
from app.services.media import MediaService
from app.storage.images import LocalImageStorage


def image_bytes(format_name: str) -> bytes:
    output = BytesIO()
    Image.new("RGB", (3, 2), "green").save(output, format=format_name)
    return output.getvalue()


@pytest.fixture
def media_client(tmp_path):
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_media_service] = lambda: MediaService(
        LocalImageStorage(tmp_path / "media")
    )
    try:
        with TestClient(app) as client:
            yield client, session_factory, tmp_path / "media"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def register(client: TestClient, username: str) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"username": username, "password": "test-password-123"},
    )
    assert response.status_code == 201


def test_first_registration_claims_legacy_plants_and_login_controls_access(media_client) -> None:
    client, session_factory, _ = media_client
    with session_factory() as session:
        session.add(Plant(name="Legacy fern"))
        session.commit()

    assert client.get("/api/v1/plants").status_code == 401
    register(client, "First_User")
    assert [plant["name"] for plant in client.get("/api/v1/plants").json()] == ["Legacy fern"]
    assert client.get("/api/v1/auth/me").json()["username"] == "first_user"

    assert client.post("/api/v1/auth/logout").status_code == 204
    assert client.get("/api/v1/plants").status_code == 401
    assert client.post(
        "/api/v1/auth/login", json={"username": "first_user", "password": "wrong-password"}
    ).status_code == 401
    assert client.post(
        "/api/v1/auth/login",
        json={"username": "first_user", "password": "test-password-123"},
    ).status_code == 200
    assert client.get("/api/v1/plants").status_code == 200


def test_image_upload_preview_delete_and_owner_isolation(media_client) -> None:
    owner, session_factory, storage_root = media_client
    register(owner, "owner_user")
    plant_id = owner.post("/api/v1/plants", json={"name": "Fern"}).json()["id"]
    observation_id = owner.post(
        "/api/v1/observations",
        json={"plant_id": plant_id, "observed_at": "2026-12-21T08:30:00Z"},
    ).json()["id"]

    image = image_bytes("PNG")
    uploaded = owner.post(
        f"/api/v1/observations/{observation_id}/media",
        files={"file": ("../../unsafe.png", image, "image/png")},
    )
    assert uploaded.status_code == 201
    media = uploaded.json()
    assert media["mime_type"] == "image/png"
    assert (media["width"], media["height"]) == (3, 2)
    assert media["file_size"] == len(image)
    assert len(list(storage_root.iterdir())) == 1
    assert owner.get(f"/api/v1/media/{media['id']}").status_code == 200
    assert owner.get(f"/api/v1/media/{media['id']}/content").content == image
    assert [item["id"] for item in owner.get(
        f"/api/v1/observations/{observation_id}/media"
    ).json()] == [media["id"]]

    other = TestClient(app)
    register(other, "other_user")
    for path in (
        f"/api/v1/plants/{plant_id}",
        f"/api/v1/observations/{observation_id}",
        f"/api/v1/observations/{observation_id}/media",
        f"/api/v1/media/{media['id']}",
        f"/api/v1/media/{media['id']}/content",
    ):
        assert other.get(path).status_code == 404
    assert other.delete(f"/api/v1/media/{media['id']}").status_code == 404
    assert other.post(
        f"/api/v1/observations/{observation_id}/media",
        files={"file": ("x.png", image, "image/png")},
    ).status_code == 404

    assert owner.delete(f"/api/v1/media/{media['id']}").status_code == 204
    assert owner.get(f"/api/v1/media/{media['id']}").status_code == 404
    assert list(storage_root.iterdir()) == []
    with session_factory() as session:
        assert session.get(MediaAsset, UUID(media["id"])) is None


@pytest.mark.parametrize(
    ("format_name", "mime_type"),
    [("JPEG", "image/jpeg"), ("PNG", "image/png"), ("WEBP", "image/webp")],
)
def test_supported_images_are_decoded(format_name: str, mime_type: str) -> None:
    image = validate_image(image_bytes(format_name), mime_type)
    assert (image.width, image.height, image.mime_type) == (3, 2, mime_type)


def test_invalid_images_and_oversized_files_are_rejected(media_client) -> None:
    client, _, storage_root = media_client
    register(client, "image_user")
    plant_id = client.post("/api/v1/plants", json={"name": "Fern"}).json()["id"]
    observation_id = client.post(
        "/api/v1/observations",
        json={"plant_id": plant_id, "observed_at": "2026-12-21T08:30:00Z"},
    ).json()["id"]
    url = f"/api/v1/observations/{observation_id}/media"
    for data, mime_type, expected in (
        (b"not an image", "image/png", 422),
        (image_bytes("PNG"), "image/jpeg", 422),
        (image_bytes("PNG"), "image/svg+xml", 415),
        (b"x" * (MAX_IMAGE_BYTES + 1), "image/png", 413),
    ):
        response = client.post(url, files={"file": ("image.png", data, mime_type)})
        assert response.status_code == expected
    assert client.get(f"/api/v1/observations/{observation_id}/media").json() == []
    assert not storage_root.exists() or list(storage_root.iterdir()) == []


def test_storage_key_cannot_escape_private_directory(tmp_path) -> None:
    storage = LocalImageStorage(tmp_path / "media")
    with pytest.raises(ValueError, match="Invalid storage key"):
        storage.path("../secret.txt")
