from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.event import EventStatus


class EventRead(BaseModel):
    id: UUID
    title: str
    description: str
    status: EventStatus
    start_at: datetime
    end_at: datetime
    branding: dict

    model_config = ConfigDict(from_attributes=True)


class PaginatedEvents(BaseModel):
    items: list[EventRead]
    page: int
    page_size: int
    total: int


class NominationRead(BaseModel):
    id: UUID
    event_id: UUID
    title: str
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VotingRulesRead(BaseModel):
    id: UUID
    event_id: UUID
    free_votes_per_period: int
    free_vote_period_hours: int
    max_free_votes_per_user: int
    paid_vote_price: float
    paid_vote_weight: int

    model_config = ConfigDict(from_attributes=True)


class EventDetail(EventRead):
    nominations: list[NominationRead] = []
    voting_rules: VotingRulesRead | None = None
