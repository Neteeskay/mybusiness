from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db.session import get_session
from app.schemas.user import UserVoteStats
from app.services.user_stats_service import UserStatsService

from app.core.deps import get_current_user
from app.schemas.user import UserRead
router = APIRouter(prefix="/users")


@router.get("/me", response_model=UserRead)
async def get_me(user=Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(user)


@router.get("/me/stats", response_model=UserVoteStats)
async def get_me_stats(
    event_id: str = Query(...),
    user=Depends(get_current_user),
    session=Depends(get_session),
) -> UserVoteStats:
    try:
        event_uuid = UUID(event_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid event id")
    service = UserStatsService(session)
    data = await service.get_free_vote_stats(user.id, event_uuid)
    return UserVoteStats(event_id=event_uuid, **data)
