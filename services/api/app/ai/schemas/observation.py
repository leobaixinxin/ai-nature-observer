from pydantic import BaseModel, ConfigDict, Field


class ObservedFeature(BaseModel):
    """A directly visible feature with image evidence."""

    model_config = ConfigDict(extra="forbid")

    feature: str = Field(min_length=1, max_length=200)
    value: str = Field(min_length=1, max_length=500)
    evidence: str = Field(min_length=1, max_length=2000)


class Hypothesis(BaseModel):
    """A model hypothesis. The score is not a calibrated probability."""

    model_config = ConfigDict(extra="forbid")

    label: str = Field(min_length=1, max_length=255)
    reason: str = Field(min_length=1, max_length=2000)
    confidence_score: float = Field(ge=0, le=1)


class ObservationAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: str = Field(min_length=1, max_length=2000)
    observed_features: list[ObservedFeature] = Field(max_length=50)
    hypotheses: list[Hypothesis] = Field(max_length=20)
    uncertainties: list[str] = Field(max_length=30)
    suggested_actions: list[str] = Field(max_length=30)
    needs_human_review: bool
