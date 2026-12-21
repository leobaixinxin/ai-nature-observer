from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MediaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    observation_id: UUID
    mime_type: str
    file_size: int
    width: int | None
    height: int | None
    checksum: str
    created_at: datetime
