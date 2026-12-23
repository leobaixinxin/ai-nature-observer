from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AIAnalysis, HumanReview, Observation, Plant


class ReviewRepository:
    def add(self, session: Session, review: HumanReview) -> HumanReview:
        session.add(review)
        session.flush()
        return review

    def list_for_analysis(self, session: Session, analysis_id: UUID) -> list[HumanReview]:
        return list(
            session.scalars(
                select(HumanReview)
                .where(HumanReview.analysis_id == analysis_id)
                .order_by(HumanReview.created_at.asc(), HumanReview.id.asc())
            )
        )

    def list_for_owner(self, session: Session, owner_id: UUID) -> list[HumanReview]:
        return list(
            session.scalars(
                select(HumanReview)
                .join(AIAnalysis)
                .join(Observation)
                .join(Plant)
                .where(Plant.owner_id == owner_id)
                .order_by(HumanReview.created_at.asc(), HumanReview.id.asc())
            )
        )
