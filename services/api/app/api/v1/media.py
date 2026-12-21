from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.auth import require_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import User
from app.schemas.media import MediaRead
from app.services.media import MediaService
from app.storage.images import LocalImageStorage

router = APIRouter(tags=["media"])
DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(require_user)]


def get_media_service() -> MediaService:
    return MediaService(LocalImageStorage(get_settings().media_storage_dir))


MediaServiceDependency = Annotated[MediaService, Depends(get_media_service)]
ImageUpload = Annotated[UploadFile, File(...)]


@router.post(
    "/observations/{observation_id}/media",
    response_model=MediaRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_media(
    observation_id: UUID,
    session: DatabaseSession,
    user: CurrentUser,
    service: MediaServiceDependency,
    file: ImageUpload,
) -> MediaRead:
    return await service.upload(session, observation_id, user.id, file)


@router.get("/observations/{observation_id}/media", response_model=list[MediaRead])
def list_media(
    observation_id: UUID,
    session: DatabaseSession,
    user: CurrentUser,
    service: MediaServiceDependency,
) -> list[MediaRead]:
    return service.list(session, observation_id, user.id)


@router.get("/media/{media_id}", response_model=MediaRead)
def get_media(
    media_id: UUID, session: DatabaseSession, user: CurrentUser, service: MediaServiceDependency
) -> MediaRead:
    return service.get(session, media_id, user.id)


@router.get("/media/{media_id}/content")
def get_media_content(
    media_id: UUID, session: DatabaseSession, user: CurrentUser, service: MediaServiceDependency
) -> FileResponse:
    media, path = service.content_path(session, media_id, user.id)
    return FileResponse(
        path,
        media_type=media.mime_type,
        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.delete("/media/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_media(
    media_id: UUID, session: DatabaseSession, user: CurrentUser, service: MediaServiceDependency
) -> None:
    service.delete(session, media_id, user.id)
