from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.participant import PaginatedParticipants, ParticipantRead
from app.services.participant_service import ParticipantService

router = APIRouter(prefix="/participants")


@router.get("/{participant_id}", response_model=ParticipantRead)
async def get_participant(participant_id: str, session: AsyncSession = Depends(get_session)) -> ParticipantRead:
    try:
        participant_uuid = UUID(participant_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid participant id")
    service = ParticipantService(session)
    participant = await service.get_participant(participant_uuid)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")
    return ParticipantRead.model_validate(participant)


@router.get("", response_model=PaginatedParticipants)
async def list_participants(
    event_id: str,
    session: AsyncSession = Depends(get_session),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> PaginatedParticipants:
    try:
        event_uuid = UUID(event_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid event id")
    service = ParticipantService(session)
    offset = (page - 1) * page_size
    participants = await service.list_by_event(event_uuid, offset, page_size)
    total = await service.count_by_event(event_uuid)
    return PaginatedParticipants(
        items=[ParticipantRead.model_validate(item) for item in participants],
        page=page,
        page_size=page_size,
        total=total,
    )
