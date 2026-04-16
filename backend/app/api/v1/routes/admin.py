from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import require_admin
from app.core.sanitize import clean_text
from app.db.session import get_session
from app.models.event import Event, Nomination, VotingRules
from app.models.participant import Participant
from app.models.payment import Payment, PaymentStatus
from app.models.user import User
from app.models.vote import Vote
from app.schemas.admin import (
    EventCreate,
    EventUpdate,
    NominationCreate,
    ParticipantCreate,
    ParticipantUpdate,
    VotingRulesUpdate,
    UserVotesUpdate,
)
from app.schemas.event import EventDetail, EventRead, NominationRead, VotingRulesRead
from app.schemas.participant import PaginatedParticipants, ParticipantRead
from app.schemas.event import PaginatedEvents

router = APIRouter(prefix="/admin")


@router.get("/events", response_model=PaginatedEvents)
async def admin_list_events(
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> PaginatedEvents:
    offset = (page - 1) * page_size
    total_result = await session.execute(select(func.count(Event.id)))
    total = int(total_result.scalar_one())
    result = await session.execute(
        select(Event).order_by(Event.start_at.desc()).offset(offset).limit(page_size)
    )
    return PaginatedEvents(
        items=[EventRead.model_validate(event) for event in result.scalars().all()],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.post("/events", response_model=EventRead, status_code=status.HTTP_201_CREATED)
async def admin_create_event(
    payload: EventCreate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> EventRead:
    event = Event(
        title=clean_text(payload.title),
        description=clean_text(payload.description),
        status=payload.status,
        start_at=payload.start_at,
        end_at=payload.end_at,
        branding=payload.branding,
    )
    session.add(event)
    await session.flush()
    session.add(
        VotingRules(
            event_id=event.id,
            free_votes_per_period=1,
            free_vote_period_hours=24,
            max_free_votes_per_user=30,
            paid_vote_price=10,
            paid_vote_weight=1,
        )
    )
    await session.commit()
    result = await session.execute(select(Event).where(Event.id == event.id))
    created = result.scalar_one()
    return EventRead.model_validate(created)


@router.patch("/events/{event_id}", response_model=EventRead)
async def admin_update_event(
    event_id: str,
    payload: EventUpdate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> EventRead:
    result = await session.execute(select(Event).where(Event.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key in {"title", "description"} and isinstance(value, str):
            value = clean_text(value)
        setattr(event, key, value)
    await session.commit()
    return EventRead.model_validate(event)


@router.post("/events/{event_id}/nominations", response_model=NominationRead, status_code=status.HTTP_201_CREATED)
async def admin_create_nomination(
    event_id: str,
    payload: NominationCreate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> NominationRead:
    nomination = Nomination(
        event_id=event_id,
        title=clean_text(payload.title),
        description=clean_text(payload.description),
    )
    session.add(nomination)
    await session.commit()
    await session.refresh(nomination)
    return NominationRead.model_validate(nomination)


@router.put("/rules/{event_id}", response_model=VotingRulesRead)
async def admin_update_rules(
    event_id: str,
    payload: VotingRulesUpdate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> VotingRulesRead:
    result = await session.execute(select(VotingRules).where(VotingRules.event_id == event_id))
    rules = result.scalar_one_or_none()
    if not rules:
        rules = VotingRules(event_id=event_id)
        session.add(rules)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(rules, key, value)
    await session.commit()
    await session.refresh(rules)
    return VotingRulesRead.model_validate(rules)


@router.get("/participants", response_model=PaginatedParticipants)
async def admin_list_participants(
    event_id: str | None = None,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> PaginatedParticipants:
    offset = (page - 1) * page_size
    base = select(Participant)
    count_base = select(func.count(Participant.id))
    if event_id:
        base = base.where(Participant.event_id == event_id)
        count_base = count_base.where(Participant.event_id == event_id)
    total = int((await session.execute(count_base)).scalar_one())
    result = await session.execute(base.order_by(Participant.created_at.desc()).offset(offset).limit(page_size))
    return PaginatedParticipants(
        items=[ParticipantRead.model_validate(item) for item in result.scalars().all()],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.post("/participants", response_model=ParticipantRead, status_code=status.HTTP_201_CREATED)
async def admin_create_participant(
    payload: ParticipantCreate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> ParticipantRead:
    data = payload.model_dump()
    data["name"] = clean_text(data.get("name"))
    data["description"] = clean_text(data.get("description"))
    participant = Participant(**data)
    session.add(participant)
    await session.commit()
    await session.refresh(participant)
    return ParticipantRead.model_validate(participant)


@router.patch("/participants/{participant_id}", response_model=ParticipantRead)
async def admin_update_participant(
    participant_id: str,
    payload: ParticipantUpdate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> ParticipantRead:
    result = await session.execute(select(Participant).where(Participant.id == participant_id))
    participant = result.scalar_one_or_none()
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        if key in {"name", "description"} and isinstance(value, str):
            value = clean_text(value)
        setattr(participant, key, value)
    await session.commit()
    return ParticipantRead.model_validate(participant)


@router.get("/analytics")
async def admin_analytics(
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> dict:
    users_count = int((await session.execute(select(func.count(User.id)))).scalar_one())
    votes_count = int((await session.execute(select(func.count(Vote.id)))).scalar_one())
    payments_sum = await session.execute(
        select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.status == PaymentStatus.SUCCEEDED)
    )
    revenue = float(payments_sum.scalar_one())
    return {
        "users": users_count,
        "votes": votes_count,
        "revenue": revenue,
    }


@router.post("/users/votes")
async def admin_add_votes(
    payload: UserVotesUpdate,
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
) -> dict:
    result = await session.execute(select(User).where(User.id == payload.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.paid_vote_balance += payload.votes
    await session.commit()
    return {"user_id": str(user.id), "paid_vote_balance": user.paid_vote_balance}


@router.get("/users")
async def admin_list_users(
    session: AsyncSession = Depends(get_session),
    _admin=Depends(require_admin),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> dict:
    offset = (page - 1) * page_size
    total_result = await session.execute(select(func.count(User.id)))
    total = int(total_result.scalar_one())
    result = await session.execute(
        select(User)
        .order_by(User.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    users = [
        {
            "id": str(user.id),
            "phone": user.phone,
            "role": user.role.value,
            "paid_vote_balance": user.paid_vote_balance,
            "created_at": user.created_at,
        }
        for user in result.scalars().all()
    ]
    return {"items": users, "page": page, "page_size": page_size, "total": total}
