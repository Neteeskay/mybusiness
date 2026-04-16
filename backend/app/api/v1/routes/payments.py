from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_session
from app.schemas.payment import PaymentConfirm, PaymentCreate, PaymentRead
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments")


@router.post("", response_model=PaymentRead)
async def create_payment(
    payload: PaymentCreate,
    session: AsyncSession = Depends(get_session),
    user=Depends(get_current_user),
) -> PaymentRead:
    service = PaymentService(session)
    payment = await service.create_payment(user, payload.votes, payload.provider)
    return PaymentRead.model_validate(payment)


@router.post("/confirm", response_model=PaymentRead)
async def confirm_payment(
    payload: PaymentConfirm,
    session: AsyncSession = Depends(get_session),
    user=Depends(get_current_user),
) -> PaymentRead:
    service = PaymentService(session)
    try:
        payment = await service.confirm_payment(payload.payment_id, user)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return PaymentRead.model_validate(payment)
