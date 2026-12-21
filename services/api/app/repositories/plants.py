from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Plant


class PlantRepository:
    def list(
        self, session: Session, owner_id: UUID, *, include_archived: bool = False
    ) -> list[Plant]:
        statement = (
            select(Plant).where(Plant.owner_id == owner_id).order_by(Plant.created_at.desc())
        )
        if not include_archived:
            statement = statement.where(Plant.archived_at.is_(None))
        return list(session.scalars(statement))

    def get(self, session: Session, plant_id: UUID, owner_id: UUID) -> Plant | None:
        return session.scalar(
            select(Plant).where(Plant.id == plant_id, Plant.owner_id == owner_id)
        )

    def create(self, session: Session, plant: Plant) -> Plant:
        session.add(plant)
        session.flush()
        return plant
