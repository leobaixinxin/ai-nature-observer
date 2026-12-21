from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Observation
from app.repositories.observations import ObservationRepository
from app.repositories.plants import PlantRepository
from app.schemas.observation import ObservationCreate, ObservationUpdate


class ObservationService:
    def __init__(
        self,
        repository: ObservationRepository | None = None,
        plant_repository: PlantRepository | None = None,
    ) -> None:
        self.repository = repository or ObservationRepository()
        self.plant_repository = plant_repository or PlantRepository()

    def list(
        self,
        session: Session,
        owner_id: UUID,
        plant_id: UUID | None = None,
        limit: int | None = None,
    ) -> list[Observation]:
        return self.repository.list(session, owner_id, plant_id=plant_id, limit=limit)

    def get(self, session: Session, observation_id: UUID, owner_id: UUID) -> Observation:
        observation = self.repository.get(session, observation_id, owner_id)
        if observation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found"
            )
        return observation

    def create(self, session: Session, payload: ObservationCreate, owner_id: UUID) -> Observation:
        plant = self.plant_repository.get(session, payload.plant_id, owner_id)
        if plant is None or plant.archived_at is not None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plant not found")
        observation = self.repository.create(session, Observation(**payload.model_dump()))
        session.commit()
        session.refresh(observation)
        return observation

    def update(
        self, session: Session, observation_id: UUID, payload: ObservationUpdate, owner_id: UUID
    ) -> Observation:
        observation = self.get(session, observation_id, owner_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(observation, field, value)
        session.commit()
        session.refresh(observation)
        return observation
