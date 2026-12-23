from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import require_user
from app.core.database import get_db
from app.models import User
from app.schemas.review import ReviewCreate, ReviewRead, ReviewStats
from app.services.reviews import ReviewService

router = APIRouter(tags=["reviews"])
DatabaseSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(require_user)]


def get_review_service() -> ReviewService:
    return ReviewService()


Service = Annotated[ReviewService, Depends(get_review_service)]


@router.post(
    "/analyses/{analysis_id}/reviews",
    response_model=ReviewRead,
    status_code=status.HTTP_201_CREATED,
)
def create_review(
    analysis_id: UUID,
    payload: ReviewCreate,
    session: DatabaseSession,
    user: CurrentUser,
    service: Service,
) -> ReviewRead:
    return ReviewRead.model_validate(service.create(session, analysis_id, user.id, payload))


@router.get("/analyses/{analysis_id}/reviews", response_model=list[ReviewRead])
def list_reviews(
    analysis_id: UUID,
    session: DatabaseSession,
    user: CurrentUser,
    service: Service,
) -> list[ReviewRead]:
    return [ReviewRead.model_validate(item) for item in service.list(session, analysis_id, user.id)]


@router.get("/reviews/stats", response_model=ReviewStats)
def review_stats(session: DatabaseSession, user: CurrentUser, service: Service) -> ReviewStats:
    return service.stats(session, user.id)
