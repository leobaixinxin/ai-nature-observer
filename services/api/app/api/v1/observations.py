from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.observation import ObservationCreate, ObservationRead, ObservationUpdate
from app.services.observations import ObservationService

router = APIRouter(prefix="/observations", tags=["observations"])
service = ObservationService()
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=ObservationRead, status_code=status.HTTP_201_CREATED)
def create_observation(payload: ObservationCreate, session: DatabaseSession) -> ObservationRead:
    return service.create(session, payload)


@router.get("", response_model=list[ObservationRead])
def list_observations(
    session: DatabaseSession,
    plant_id: UUID | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
) -> list[ObservationRead]:
    return service.list(session, plant_id, limit)


@router.get("/{observation_id}", response_model=ObservationRead)
def get_observation(observation_id: UUID, session: DatabaseSession) -> ObservationRead:
    return service.get(session, observation_id)


@router.patch("/{observation_id}", response_model=ObservationRead)
def update_observation(
    observation_id: UUID,
    payload: ObservationUpdate,
    session: DatabaseSession,
) -> ObservationRead:
    return service.update(session, observation_id, payload)
