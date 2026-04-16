from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.vote import VoteType


class VoteCreate(BaseModel):
    participant_id: UUID


class PaidVoteCreate(BaseModel):
    participant_id: UUID
    votes: int = Field(ge=1, le=1000)


class VoteRead(BaseModel):
    id: UUID
    user_id: UUID
    event_id: UUID
    participant_id: UUID
    vote_type: VoteType
    weight: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VoteResult(BaseModel):
    participant_id: UUID
    total_votes: int
    free_votes: int
    paid_votes: int
    vote_type: VoteType
    weight: int
    created_at: datetime
