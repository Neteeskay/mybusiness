from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import Event, EventStatus


class EventService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_event(self, event_id: UUID) -> Event | None:
        result = await self.session.execute(select(Event).where(Event.id == event_id))
        return result.scalar_one_or_none()

    async def get_active_event(self, event_id: UUID) -> Event | None:
        result = await self.session.execute(
            select(Event).where(Event.id == event_id, Event.status == EventStatus.ACTIVE)
        )
        return result.scalar_one_or_none()
