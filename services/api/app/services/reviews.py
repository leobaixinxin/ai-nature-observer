from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import AIAnalysis, HumanReview
from app.repositories.analyses import AnalysisRepository
from app.repositories.reviews import ReviewRepository
from app.schemas.review import ReviewCreate, ReviewStats


class ReviewService:
    def __init__(
        self,
        analyses: AnalysisRepository | None = None,
        reviews: ReviewRepository | None = None,
    ) -> None:
        self.analyses = analyses or AnalysisRepository()
        self.reviews = reviews or ReviewRepository()

    def _analysis(self, session: Session, analysis_id: UUID, owner_id: UUID) -> AIAnalysis:
        analysis = self.analyses.get(session, analysis_id, owner_id)
        if analysis is None:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return analysis

    def create(
        self, session: Session, analysis_id: UUID, owner_id: UUID, payload: ReviewCreate
    ) -> HumanReview:
        analysis = self._analysis(session, analysis_id, owner_id)
        if analysis.status != "succeeded":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Analysis is not reviewable"
            )
        if payload.status == "confirmed" and payload.label not in {
            item["label"] for item in analysis.result_json["hypotheses"]
        }:
            raise HTTPException(status_code=422, detail="Select a candidate from the analysis")

        review = self.reviews.add(
            session,
            HumanReview(
                analysis_id=analysis_id,
                reviewer_id=owner_id,
                status=payload.status,
                corrected_result={"label": payload.label} if payload.label else None,
                reason=payload.reason,
            ),
        )
        session.commit()
        session.refresh(review)
        return review

    def list(self, session: Session, analysis_id: UUID, owner_id: UUID) -> list[HumanReview]:
        self._analysis(session, analysis_id, owner_id)
        return self.reviews.list_for_analysis(session, analysis_id)

    def stats(self, session: Session, owner_id: UUID) -> ReviewStats:
        history = self.reviews.list_for_owner(session, owner_id)
        latest = {review.analysis_id: review for review in history}
        counts = {key: 0 for key in ("confirmed", "corrected", "rejected", "unable_to_determine")}
        for review in latest.values():
            counts[review.status] += 1
        return ReviewStats(
            reviewed_analyses=len(latest),
            correction_events=sum(review.status == "corrected" for review in history),
            **counts,
        )
