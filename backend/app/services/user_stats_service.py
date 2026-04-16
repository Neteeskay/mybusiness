from datetime import datetime, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.user import User


class UserStatsService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_free_vote_stats(self, user_id: UUID, event_id: UUID) -> dict:
        user_result = await self.session.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        if not user:
            return {
                "free_votes_remaining_period": 0,
                "free_votes_remaining_total": 0,
                "free_votes_next_available_at": None,
            }
        timezone = ZoneInfo(settings.DAILY_FREE_VOTE_TIMEZONE)
        now = datetime.now(timezone)
        next_available = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        balance = max(user.free_vote_balance, 0)

        return {
            "free_votes_remaining_period": balance,
            "free_votes_remaining_total": balance,
            "free_votes_next_available_at": next_available,
        }
