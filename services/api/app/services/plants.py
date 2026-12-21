from datetime import UTC, datetime
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Plant
from app.repositories.plants import PlantRepository
from app.schemas.plant import PlantCreate, PlantUpdate


class PlantService:
    def __init__(self, repository: PlantRepository | None = None) -> None:
        self.repository = repository or PlantRepository()

    def list(
        self, session: Session, owner_id: UUID, *, include_archived: bool = False
    ) -> list[Plant]:
        return self.repository.list(session, owner_id, include_archived=include_archived)

    def get(self, session: Session, plant_id: UUID, owner_id: UUID) -> Plant:
        plant = self.repository.get(session, plant_id, owner_id)
        if plant is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plant not found")
        return plant

    def create(self, session: Session, payload: PlantCreate, owner_id: UUID) -> Plant:
        plant = self.repository.create(session, Plant(**payload.model_dump(), owner_id=owner_id))
        session.commit()
        session.refresh(plant)
        return plant

    def update(
        self, session: Session, plant_id: UUID, payload: PlantUpdate, owner_id: UUID
    ) -> Plant:
        plant = self.get(session, plant_id, owner_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(plant, field, value)
        session.commit()
        session.refresh(plant)
        return plant

    def archive(self, session: Session, plant_id: UUID, owner_id: UUID) -> Plant:
        plant = self.get(session, plant_id, owner_id)
        plant.archived_at = datetime.now(UTC)
        session.commit()
        session.refresh(plant)
        return plant
