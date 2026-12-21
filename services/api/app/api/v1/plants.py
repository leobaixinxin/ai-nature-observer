from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import require_user
from app.core.database import get_db
from app.models import User
from app.schemas.plant import PlantCreate, PlantRead, PlantUpdate
from app.services.plants import PlantService

router = APIRouter(prefix="/plants", tags=["plants"])
service = PlantService()
DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(require_user)]


@router.post("", response_model=PlantRead, status_code=status.HTTP_201_CREATED)
def create_plant(payload: PlantCreate, session: DatabaseSession, user: CurrentUser) -> PlantRead:
    return service.create(session, payload, user.id)


@router.get("", response_model=list[PlantRead])
def list_plants(
    session: DatabaseSession, user: CurrentUser, include_archived: bool = False
) -> list[PlantRead]:
    return service.list(session, user.id, include_archived=include_archived)


@router.get("/{plant_id}", response_model=PlantRead)
def get_plant(plant_id: UUID, session: DatabaseSession, user: CurrentUser) -> PlantRead:
    return service.get(session, plant_id, user.id)


@router.patch("/{plant_id}", response_model=PlantRead)
def update_plant(
    plant_id: UUID, payload: PlantUpdate, session: DatabaseSession, user: CurrentUser
) -> PlantRead:
    return service.update(session, plant_id, payload, user.id)


@router.post("/{plant_id}/archive", response_model=PlantRead)
def archive_plant(plant_id: UUID, session: DatabaseSession, user: CurrentUser) -> PlantRead:
    return service.archive(session, plant_id, user.id)
