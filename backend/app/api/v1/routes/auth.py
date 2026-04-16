from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_session
from app.schemas.auth import AuthRequestCode, AuthSession, AuthVerifyCode, RefreshTokenRequest, TokenPair
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth")


@router.post("/request-code")
async def request_code(payload: AuthRequestCode, session: AsyncSession = Depends(get_session)) -> dict:
    service = AuthService(session)
    try:
        code = await service.request_code(payload.phone)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="rate_limited")
    if settings.ENVIRONMENT == "local":
        return {"status": "ok", "code": code}
    return {"status": "ok"}


@router.post("/verify-code", response_model=AuthSession)
async def verify_code(payload: AuthVerifyCode, session: AsyncSession = Depends(get_session)) -> AuthSession:
    service = AuthService(session)
    try:
        user, access_token, refresh_token, expires_in = await service.verify_code(
            payload.phone,
            payload.code,
            payload.device_fingerprint,
        )
    except ValueError as exc:
        detail = str(exc)
        if detail == "rate_limited":
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="rate_limited")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid code")

    return AuthSession(
        phone=user.phone,
        issued_at=datetime.now(timezone.utc),
        tokens=TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in,
        ),
    )


@router.post("/refresh", response_model=TokenPair)
async def refresh_token(payload: RefreshTokenRequest, session: AsyncSession = Depends(get_session)) -> TokenPair:
    service = AuthService(session)
    try:
        access_token, refresh_token, expires_in = await service.refresh_session(payload.refresh_token)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
    )
