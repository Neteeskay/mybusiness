from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.participant import Participant


class ParticipantService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_participant(self, participant_id: UUID) -> Participant | None:
        result = await self.session.execute(select(Participant).where(Participant.id == participant_id))
        return result.scalar_one_or_none()

    async def list_by_event(self, event_id: UUID, offset: int, limit: int) -> list[Participant]:
        result = await self.session.execute(
            select(Participant)
            .where(Participant.event_id == event_id)
            .order_by(Participant.total_votes.desc())
            .offset(offset)
            .limit(limit)
        )
        return result.scalars().all()

    async def count_by_event(self, event_id: UUID) -> int:
        result = await self.session.execute(
            select(func.count(Participant.id)).where(Participant.event_id == event_id)
        )
        return int(result.scalar_one())
