from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ParticipantRead(BaseModel):
    id: UUID
    event_id: UUID
    nomination_id: UUID | None
    name: str
    description: str
    photo_url: str | None
    video_url: str | None
    free_votes: int
    paid_votes: int
    total_votes: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedParticipants(BaseModel):
    items: list[ParticipantRead]
    page: int
    page_size: int
    total: int
