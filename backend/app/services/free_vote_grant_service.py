import asyncio
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import or_, update

from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.models.user import User


def _today() -> date:
    return datetime.now(ZoneInfo(settings.DAILY_FREE_VOTE_TIMEZONE)).date()


def _seconds_until_next_midnight() -> float:
    timezone = ZoneInfo(settings.DAILY_FREE_VOTE_TIMEZONE)
    now = datetime.now(timezone)
    next_midnight = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return max((next_midnight - now).total_seconds(), 1.0)


async def grant_daily_free_votes() -> int:
    today = _today()
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            update(User)
            .where(or_(User.last_free_vote_grant_date.is_(None), User.last_free_vote_grant_date < today))
            .values(
                free_vote_balance=User.free_vote_balance + settings.DAILY_FREE_VOTES,
                last_free_vote_grant_date=today,
            )
        )
        await session.commit()
        return int(result.rowcount or 0)


async def daily_free_vote_loop() -> None:
    await grant_daily_free_votes()
    while True:
        await asyncio.sleep(_seconds_until_next_midnight())
        await grant_daily_free_votes()
