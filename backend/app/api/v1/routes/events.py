from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.event import Event
from app.schemas.event import EventDetail, EventRead, PaginatedEvents

router = APIRouter()


@router.get("", response_model=PaginatedEvents)
async def list_events(
    session: AsyncSession = Depends(get_session),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> PaginatedEvents:
    offset = (page - 1) * page_size
    total_result = await session.execute(select(func.count(Event.id)))
    total = int(total_result.scalar_one())

    result = await session.execute(
        select(Event).order_by(Event.start_at.desc()).offset(offset).limit(page_size)
    )
    events = result.scalars().all()
    return PaginatedEvents(
        items=[EventRead.model_validate(event) for event in events],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/{event_id}", response_model=EventDetail)
async def get_event(event_id: str, session: AsyncSession = Depends(get_session)) -> EventDetail:
    try:
        event_uuid = UUID(event_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid event id")
    result = await session.execute(
        select(Event)
        .options(selectinload(Event.nominations), selectinload(Event.voting_rules))
        .where(Event.id == event_uuid)
    )
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    return EventDetail.model_validate(event)
