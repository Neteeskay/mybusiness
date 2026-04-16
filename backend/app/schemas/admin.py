from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.event import EventStatus


class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(default="")
    status: EventStatus = EventStatus.DRAFT
    start_at: datetime
    end_at: datetime
    branding: dict = Field(default_factory=dict)


class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: EventStatus | None = None
    start_at: datetime | None = None
    end_at: datetime | None = None
    branding: dict | None = None


class NominationCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    description: str = Field(default="")


class ParticipantCreate(BaseModel):
    event_id: UUID
    nomination_id: UUID | None = None
    name: str = Field(min_length=2, max_length=180)
    description: str = Field(default="")
    photo_url: str | None = None
    video_url: str | None = None


class ParticipantUpdate(BaseModel):
    nomination_id: UUID | None = None
    name: str | None = None
    description: str | None = None
    photo_url: str | None = None
    video_url: str | None = None


class VotingRulesUpdate(BaseModel):
    free_votes_per_period: int | None = None
    free_vote_period_hours: int | None = None
    max_free_votes_per_user: int | None = None
    paid_vote_price: float | None = None
    paid_vote_weight: int | None = None


class UserVotesUpdate(BaseModel):
    user_id: UUID
    votes: int = Field(ge=1, le=10000)
