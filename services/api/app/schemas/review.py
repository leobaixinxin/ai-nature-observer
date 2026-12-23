from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

ReviewStatus = Literal["confirmed", "corrected", "rejected", "unable_to_determine"]


class ReviewCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: ReviewStatus
    label: str | None = Field(default=None, min_length=1, max_length=255)
    reason: str | None = Field(default=None, min_length=1, max_length=2000)

    @model_validator(mode="after")
    def check_fields(self) -> "ReviewCreate":
        if self.status in ("confirmed", "corrected") and not self.label:
            raise ValueError("A label is required for confirmation or correction")
        if self.status in ("corrected", "rejected") and not self.reason:
            raise ValueError("A reason is required for correction or rejection")
        if self.status in ("rejected", "unable_to_determine") and self.label:
            raise ValueError("A label is only allowed for confirmation or correction")
        return self


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    analysis_id: UUID
    reviewer_id: UUID | None
    status: ReviewStatus
    corrected_result: dict | None
    reason: str | None
    created_at: datetime


class ReviewStats(BaseModel):
    reviewed_analyses: int
    confirmed: int
    corrected: int
    rejected: int
    unable_to_determine: int
    correction_events: int
