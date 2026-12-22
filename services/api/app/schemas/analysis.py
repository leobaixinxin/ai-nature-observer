from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.ai.schemas.observation import ObservationAnalysis
from app.models import AIAnalysis


class AnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    observation_id: UUID
    provider: str
    model_name: str
    prompt_version: str
    status: str
    result: ObservationAnalysis | None
    raw_response: dict | None
    latency_ms: int | None
    input_tokens: int | None
    output_tokens: int | None
    error_code: str | None
    created_at: datetime

    @classmethod
    def from_model(cls, analysis: AIAnalysis) -> "AnalysisRead":
        result = None
        if analysis.status == "succeeded":
            result = ObservationAnalysis.model_validate(analysis.result_json)
        return cls(
            id=analysis.id,
            observation_id=analysis.observation_id,
            provider=analysis.provider,
            model_name=analysis.model_name,
            prompt_version=analysis.prompt_version,
            status=analysis.status,
            result=result,
            raw_response=analysis.raw_response,
            latency_ms=analysis.latency_ms,
            input_tokens=analysis.input_tokens,
            output_tokens=analysis.output_tokens,
            error_code=analysis.error_code,
            created_at=analysis.created_at,
        )
