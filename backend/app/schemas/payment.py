from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.payment import PaymentProvider, PaymentStatus, TransactionType


class PaymentCreate(BaseModel):
    votes: int = Field(ge=1, le=1000)
    provider: PaymentProvider = PaymentProvider.MOCK


class PaymentConfirm(BaseModel):
    payment_id: UUID


class PaymentRead(BaseModel):
    id: UUID
    user_id: UUID
    provider: PaymentProvider
    status: PaymentStatus
    amount: float
    currency: str
    votes_purchased: int
    external_payment_id: str
    confirmed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionRead(BaseModel):
    id: UUID
    user_id: UUID
    payment_id: UUID | None
    transaction_type: TransactionType
    votes_delta: int
    balance_after: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
