from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AIAnalysis, Observation, Plant


class AnalysisRepository:
    def add(self, session: Session, analysis: AIAnalysis) -> AIAnalysis:
        session.add(analysis)
        session.flush()
        return analysis

    def get(self, session: Session, analysis_id: UUID, owner_id: UUID) -> AIAnalysis | None:
        return session.scalar(
            select(AIAnalysis)
            .join(Observation)
            .join(Plant)
            .where(AIAnalysis.id == analysis_id, Plant.owner_id == owner_id)
        )

    def get_processing(
        self, session: Session, observation_id: UUID, owner_id: UUID
    ) -> AIAnalysis | None:
        return session.scalar(
            select(AIAnalysis)
            .join(Observation)
            .join(Plant)
            .where(
                AIAnalysis.observation_id == observation_id,
                AIAnalysis.status == "processing",
                Plant.owner_id == owner_id,
            )
            .order_by(AIAnalysis.created_at.desc())
        )

    def list_for_observation(
        self, session: Session, observation_id: UUID, owner_id: UUID
    ) -> list[AIAnalysis]:
        return list(
            session.scalars(
                select(AIAnalysis)
                .join(Observation)
                .join(Plant)
                .where(AIAnalysis.observation_id == observation_id, Plant.owner_id == owner_id)
                .order_by(AIAnalysis.created_at.desc())
            )
        )
