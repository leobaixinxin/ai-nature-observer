from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Observation, Plant


class ObservationRepository:
    def list(
        self,
        session: Session,
        owner_id: UUID,
        *,
        plant_id: UUID | None = None,
        limit: int | None = None,
    ) -> list[Observation]:
        statement = (
            select(Observation)
            .join(Plant)
            .where(Plant.owner_id == owner_id)
            .order_by(Observation.observed_at.desc())
        )
        if plant_id:
            statement = statement.where(Observation.plant_id == plant_id)
        if limit is not None:
            statement = statement.limit(limit)
        return list(session.scalars(statement))

    def get(self, session: Session, observation_id: UUID, owner_id: UUID) -> Observation | None:
        return session.scalar(
            select(Observation)
            .join(Plant)
            .where(Observation.id == observation_id, Plant.owner_id == owner_id)
        )

    def create(self, session: Session, observation: Observation) -> Observation:
        session.add(observation)
        session.flush()
        return observation
