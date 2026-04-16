from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.user import UserRole


class UserRead(BaseModel):
    id: UUID
    phone: str
    role: UserRole
    is_verified: bool
    free_vote_balance: int
    paid_vote_balance: int
    created_at: datetime
    last_login_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class UserVoteStats(BaseModel):
    event_id: UUID
    free_votes_remaining_period: int
    free_votes_remaining_total: int
    free_votes_next_available_at: datetime | None
