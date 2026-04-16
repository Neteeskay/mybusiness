from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.antifraud_service import AntifraudService

router = APIRouter(prefix="/antifraud")


@router.post("/captcha", status_code=status.HTTP_201_CREATED)
async def issue_captcha(session: AsyncSession = Depends(get_session)) -> dict:
    service = AntifraudService(session)
    token = await service.issue_captcha()
    return {"captcha_token": token, "expires_in": 300}


@router.post("/captcha/verify", status_code=status.HTTP_200_OK)
async def verify_captcha(token: str, session: AsyncSession = Depends(get_session)) -> dict:
    service = AntifraudService(session)
    valid = await service.verify_captcha(token)
    return {"valid": valid}
