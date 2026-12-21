from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MediaAsset, Observation, Plant


class MediaRepository:
    def list_for_observation(self, session: Session, observation_id: UUID) -> list[MediaAsset]:
        return list(
            session.scalars(
                select(MediaAsset)
                .where(MediaAsset.observation_id == observation_id)
                .order_by(MediaAsset.created_at.desc())
            )
        )

    def get(self, session: Session, media_id: UUID, owner_id: UUID) -> MediaAsset | None:
        return session.scalar(
            select(MediaAsset)
            .join(Observation)
            .join(Plant)
            .where(MediaAsset.id == media_id, Plant.owner_id == owner_id)
        )

    def add(self, session: Session, media: MediaAsset) -> None:
        session.add(media)
