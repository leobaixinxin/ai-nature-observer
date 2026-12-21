from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Plant


class PlantRepository:
    def list(self, session: Session, *, include_archived: bool = False) -> list[Plant]:
        statement = select(Plant).order_by(Plant.created_at.desc())
        if not include_archived:
            statement = statement.where(Plant.archived_at.is_(None))
        return list(session.scalars(statement))

    def get(self, session: Session, plant_id: UUID) -> Plant | None:
        return session.get(Plant, plant_id)

    def create(self, session: Session, plant: Plant) -> Plant:
        session.add(plant)
        session.flush()
        return plant
