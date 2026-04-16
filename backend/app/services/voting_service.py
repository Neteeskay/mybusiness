from datetime import datetime, timezone

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.redis import get_redis
from app.core.security import hash_value
from app.models.event import VotingRules
from app.models.participant import Participant
from app.models.user import User
from app.models.vote import Vote, VoteType
from app.services.payment_service import PaymentService
from app.services.realtime_service import RealtimeService


class VotingService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.redis = get_redis()

    async def _commit_if_open(self) -> None:
        if self.session.in_transaction():
            await self.session.commit()

    async def _get_rules(self, event_id) -> VotingRules | None:
        result = await self.session.execute(select(VotingRules).where(VotingRules.event_id == event_id))
        return result.scalar_one_or_none()

    async def _free_votes_used(self, user_id, event_id) -> int:
        result = await self.session.execute(
            select(func.count(Vote.id))
            .where(Vote.user_id == user_id, Vote.event_id == event_id, Vote.vote_type == VoteType.FREE)
        )
        return int(result.scalar_one())

    def _period_bucket(self, period_hours: int) -> int:
        now = datetime.now(timezone.utc).timestamp()
        return int(now // (period_hours * 3600))

    async def cast_free_vote(
        self,
        user: User,
        participant: Participant,
        ip_address: str | None,
        device_fingerprint: str | None,
    ) -> Vote:
        rules = await self._get_rules(participant.event_id)
        if not rules:
            raise ValueError("rules_not_configured")

        if user.free_vote_balance <= 0:
            raise ValueError("insufficient_free_votes")

        vote = Vote(
            user_id=user.id,
            event_id=participant.event_id,
            participant_id=participant.id,
            vote_type=VoteType.FREE,
            weight=1,
            ip_hash=hash_value(ip_address),
            device_fingerprint_hash=hash_value(device_fingerprint),
        )
        transaction = self.session.begin() if not self.session.in_transaction() else self.session.begin_nested()
        async with transaction:
            balance_result = await self.session.execute(
                update(User)
                .where(User.id == user.id, User.free_vote_balance > 0)
                .values(free_vote_balance=User.free_vote_balance - 1)
                .returning(User.free_vote_balance)
            )
            updated_balance = balance_result.scalar_one_or_none()
            if updated_balance is None:
                raise ValueError("insufficient_free_votes")
            user.free_vote_balance = updated_balance
            participant.free_votes += 1
            participant.total_votes += 1
            self.session.add(user)
            self.session.add(vote)
        await self._commit_if_open()
        await RealtimeService().publish_vote_update(
            event_id=str(participant.event_id),
            participant_id=str(participant.id),
            total_votes=participant.total_votes,
            free_votes=participant.free_votes,
            paid_votes=participant.paid_votes,
        )
        return vote

    async def cast_paid_vote(
        self,
        user: User,
        participant: Participant,
        votes: int,
        ip_address: str | None,
        device_fingerprint: str | None,
    ) -> Vote:
        if votes <= 0:
            raise ValueError("invalid_votes")

        rules = await self._get_rules(participant.event_id)
        paid_weight = rules.paid_vote_weight if rules else 1

        payment_service = PaymentService(self.session)
        vote = Vote(
            user_id=user.id,
            event_id=participant.event_id,
            participant_id=participant.id,
            vote_type=VoteType.PAID,
            weight=paid_weight * votes,
            ip_hash=hash_value(ip_address),
            device_fingerprint_hash=hash_value(device_fingerprint),
        )
        transaction = self.session.begin() if not self.session.in_transaction() else self.session.begin_nested()
        async with transaction:
            await payment_service.spend_votes(user, participant.id, votes, paid_weight)
            participant.paid_votes += votes * paid_weight
            participant.total_votes += votes * paid_weight
            self.session.add(vote)
        await self._commit_if_open()
        await RealtimeService().publish_vote_update(
            event_id=str(participant.event_id),
            participant_id=str(participant.id),
            total_votes=participant.total_votes,
            free_votes=participant.free_votes,
            paid_votes=participant.paid_votes,
        )
        return vote
