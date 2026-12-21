import logging
from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models import MediaAsset
from app.repositories.media import MediaRepository
from app.repositories.observations import ObservationRepository
from app.services.image_validation import MAX_IMAGE_BYTES, ImageValidationError, validate_image
from app.storage.images import LocalImageStorage

logger = logging.getLogger(__name__)


class MediaService:
    def __init__(
        self,
        storage: LocalImageStorage,
        repository: MediaRepository | None = None,
        observation_repository: ObservationRepository | None = None,
    ) -> None:
        self.storage = storage
        self.repository = repository or MediaRepository()
        self.observation_repository = observation_repository or ObservationRepository()

    def list(self, session: Session, observation_id: UUID, owner_id: UUID) -> list[MediaAsset]:
        self._require_observation(session, observation_id, owner_id)
        return self.repository.list_for_observation(session, observation_id)

    def get(self, session: Session, media_id: UUID, owner_id: UUID) -> MediaAsset:
        media = self.repository.get(session, media_id, owner_id)
        if media is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media not found")
        return media

    async def upload(
        self, session: Session, observation_id: UUID, owner_id: UUID, file: UploadFile
    ) -> MediaAsset:
        self._require_observation(session, observation_id, owner_id)
        data = await file.read(MAX_IMAGE_BYTES + 1)
        try:
            image = validate_image(data, file.content_type)
        except ImageValidationError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

        key = self.storage.save(image.data, image.extension)
        media = MediaAsset(
            observation_id=observation_id,
            storage_key=key,
            mime_type=image.mime_type,
            file_size=len(image.data),
            width=image.width,
            height=image.height,
            checksum=image.checksum,
        )
        try:
            self.repository.add(session, media)
            session.commit()
            session.refresh(media)
        except Exception:
            session.rollback()
            try:
                self.storage.delete(key)
            except OSError:
                logger.exception("Could not clean up image after database failure")
            raise
        return media

    def delete(self, session: Session, media_id: UUID, owner_id: UUID) -> None:
        media = self.get(session, media_id, owner_id)
        key = media.storage_key
        session.delete(media)
        session.commit()
        try:
            self.storage.delete(key)
        except OSError as exc:
            logger.exception("Image file cleanup failed after media record deletion")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Media record deleted but file cleanup failed",
            ) from exc

    def content_path(
        self, session: Session, media_id: UUID, owner_id: UUID
    ) -> tuple[MediaAsset, str]:
        media = self.get(session, media_id, owner_id)
        path = self.storage.path(media.storage_key)
        if not path.is_file():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Media file not found"
            )
        return media, str(path)

    def _require_observation(self, session: Session, observation_id: UUID, owner_id: UUID) -> None:
        if self.observation_repository.get(session, observation_id, owner_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found"
            )
