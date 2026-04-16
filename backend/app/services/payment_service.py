from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.event import VotingRules
from app.models.payment import Payment, PaymentProvider, PaymentStatus, Transaction, TransactionType
from app.models.user import User
from app.services.payment_provider import MockPaymentProvider


class PaymentService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.provider = MockPaymentProvider()

    async def create_payment(self, user: User, votes: int, provider: PaymentProvider) -> Payment:
        amount = 10.0 * votes
        intent = self.provider.create_payment(amount=amount, currency="RUB")

        payment = Payment(
            user_id=user.id,
            provider=provider,
            status=PaymentStatus.PENDING,
            amount=amount,
            currency="RUB",
            votes_purchased=votes,
            external_payment_id=intent.payment_id,
        )
        self.session.add(payment)
        await self.session.commit()
        return payment

    async def confirm_payment(self, payment_id: UUID, user: User) -> Payment:
        result = await self.session.execute(
            select(Payment).where(Payment.id == payment_id, Payment.user_id == user.id)
        )
        payment = result.scalar_one_or_none()
        if not payment:
            raise ValueError("payment_not_found")
        if payment.status != PaymentStatus.PENDING:
            return payment

        confirmed = self.provider.confirm_payment(payment.external_payment_id)
        if not confirmed:
            payment.status = PaymentStatus.FAILED
            await self.session.commit()
            return payment

        payment.status = PaymentStatus.SUCCEEDED
        payment.confirmed_at = datetime.now(timezone.utc)
        user.paid_vote_balance += payment.votes_purchased

        transaction = Transaction(
            user_id=user.id,
            payment_id=payment.id,
            transaction_type=TransactionType.PURCHASE,
            votes_delta=payment.votes_purchased,
            balance_after=user.paid_vote_balance,
        )
        self.session.add(transaction)
        await self.session.commit()
        return payment

    async def spend_votes(self, user: User, participant_id: UUID, votes: int, weight: int) -> Transaction:
        if user.paid_vote_balance < votes:
            raise ValueError("insufficient_balance")
        user.paid_vote_balance -= votes
        transaction = Transaction(
            user_id=user.id,
            payment_id=None,
            transaction_type=TransactionType.SPEND,
            votes_delta=-votes,
            balance_after=user.paid_vote_balance,
        )
        self.session.add(transaction)
        return transaction
