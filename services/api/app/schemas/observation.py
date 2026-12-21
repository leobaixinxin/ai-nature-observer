from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ObservationSource = Literal["manual", "camera", "import"]


class ObservationCreate(BaseModel):
    plant_id: UUID
    observed_at: datetime
    source: ObservationSource = "manual"
    note: str | None = Field(default=None, max_length=5000)


class ObservationUpdate(BaseModel):
    observed_at: datetime | None = None
    source: ObservationSource | None = None
    note: str | None = Field(default=None, max_length=5000)


class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    plant_id: UUID
    observed_at: datetime
    source: str
    note: str | None
    created_at: datetime
