from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_session
from app.schemas.vote import PaidVoteCreate, VoteCreate, VoteResult
from app.services.antifraud_service import AntifraudService
from app.services.event_service import EventService
from app.services.participant_service import ParticipantService
from app.services.voting_service import VotingService

router = APIRouter(prefix="/votes")


@router.post("/free", response_model=VoteResult)
async def cast_free_vote(
    payload: VoteCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user=Depends(get_current_user),
) -> VoteResult:
    participant_service = ParticipantService(session)
    participant = await participant_service.get_participant(payload.participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")

    event_service = EventService(session)
    event = await event_service.get_active_event(participant.event_id)
    if not event:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Event is not active")

    voting_service = VotingService(session)
    antifraud = AntifraudService(session)
    try:
        await antifraud.check_vote(
            user_id=user.id,
            event_id=participant.event_id,
            ip_address=request.client.host if request.client else None,
            device_fingerprint=request.headers.get("X-Device-Fingerprint"),
            captcha_token=request.headers.get("X-Captcha-Token"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc))
    try:
        vote = await voting_service.cast_free_vote(
            user=user,
            participant=participant,
            ip_address=request.client.host if request.client else None,
            device_fingerprint=request.headers.get("X-Device-Fingerprint"),
        )
    except ValueError as exc:
        detail = str(exc)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

    return VoteResult(
        participant_id=participant.id,
        total_votes=participant.total_votes,
        free_votes=participant.free_votes,
        paid_votes=participant.paid_votes,
        vote_type=vote.vote_type,
        weight=vote.weight,
        created_at=vote.created_at,
    )


@router.post("/paid", response_model=VoteResult)
async def cast_paid_vote(
    payload: PaidVoteCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
    user=Depends(get_current_user),
) -> VoteResult:
    participant_service = ParticipantService(session)
    participant = await participant_service.get_participant(payload.participant_id)
    if not participant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant not found")

    event_service = EventService(session)
    event = await event_service.get_active_event(participant.event_id)
    if not event:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Event is not active")

    voting_service = VotingService(session)
    antifraud = AntifraudService(session)
    try:
        await antifraud.check_vote(
            user_id=user.id,
            event_id=participant.event_id,
            ip_address=request.client.host if request.client else None,
            device_fingerprint=request.headers.get("X-Device-Fingerprint"),
            captcha_token=request.headers.get("X-Captcha-Token"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(exc))
    try:
        vote = await voting_service.cast_paid_vote(
            user=user,
            participant=participant,
            votes=payload.votes,
            ip_address=request.client.host if request.client else None,
            device_fingerprint=request.headers.get("X-Device-Fingerprint"),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    return VoteResult(
        participant_id=participant.id,
        total_votes=participant.total_votes,
        free_votes=participant.free_votes,
        paid_votes=participant.paid_votes,
        vote_type=vote.vote_type,
        weight=vote.weight,
        created_at=vote.created_at,
    )
