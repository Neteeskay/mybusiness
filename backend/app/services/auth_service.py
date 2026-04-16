from datetime import datetime, timezone
from random import randint
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, create_refresh_token, hash_token, hash_value, normalize_phone
from app.core.config import settings
from app.models.user import UserRole
from sqlalchemy import func
from app.db.redis import get_redis
from app.models.user import RefreshToken, User


SMS_CODE_TTL_SECONDS = 300


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.redis = get_redis()

    async def request_code(self, phone: str) -> str:
        normalized = normalize_phone(phone)
        key = f"auth:req:{normalized}"
        count = await self.redis.incr(key)
        if count == 1:
            await self.redis.expire(key, settings.AUTH_WINDOW_SECONDS)
        if count > settings.AUTH_REQUEST_LIMIT:
            raise ValueError("rate_limited")
        code = str(randint(1000, 9999))
        await self.redis.setex(f"sms:code:{normalized}", SMS_CODE_TTL_SECONDS, code)
        return code

    async def verify_code(self, phone: str, code: str, device_fingerprint: str | None) -> tuple[User, str, str, int]:
        normalized = normalize_phone(phone)
        stored = await self.redis.get(f"sms:code:{normalized}")
        if not stored or stored != code:
            attempt_key = f"auth:verify:{normalized}"
            attempts = await self.redis.incr(attempt_key)
            if attempts == 1:
                await self.redis.expire(attempt_key, settings.AUTH_WINDOW_SECONDS)
            if attempts > settings.AUTH_VERIFY_LIMIT:
                raise ValueError("rate_limited")
            raise ValueError("invalid_code")
        await self.redis.delete(f"sms:code:{normalized}")

        result = await self.session.execute(select(User).where(User.phone == normalized))
        user = result.scalar_one_or_none()
        fingerprint_hash = hash_value(device_fingerprint)
        role = UserRole.USER
        if settings.ADMIN_PHONE and normalized == settings.ADMIN_PHONE:
            role = UserRole.ADMIN
        elif settings.ENVIRONMENT == "local":
            admins_count = await self.session.execute(select(func.count(User.id)).where(User.role == UserRole.ADMIN))
            if int(admins_count.scalar_one()) == 0:
                role = UserRole.ADMIN

        if not user:
            today = datetime.now(ZoneInfo(settings.DAILY_FREE_VOTE_TIMEZONE)).date()
            user = User(
                phone=normalized,
                is_verified=True,
                device_fingerprint_hash=fingerprint_hash,
                role=role,
                free_vote_balance=settings.NEW_USER_FREE_VOTES,
                last_free_vote_grant_date=today,
                paid_vote_balance=0,
            )
            self.session.add(user)
        else:
            user.is_verified = True
            user.device_fingerprint_hash = fingerprint_hash
            if role == UserRole.ADMIN:
                user.role = UserRole.ADMIN

        user.last_login_at = datetime.now(timezone.utc)
        await self.session.flush()

        access_token = create_access_token(str(user.id))
        refresh_token, expires_at = create_refresh_token(str(user.id))
        token_hash = hash_token(refresh_token)

        self.session.add(RefreshToken(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
        await self.session.commit()

        expires_in = int((expires_at - datetime.now(timezone.utc)).total_seconds())
        return user, access_token, refresh_token, expires_in

    async def refresh_session(self, refresh_token: str) -> tuple[str, str, int]:
        token_hash = hash_token(refresh_token)
        result = await self.session.execute(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        token = result.scalar_one_or_none()
        if not token or token.revoked_at:
            raise ValueError("invalid_refresh")
        if token.expires_at < datetime.now(timezone.utc):
            raise ValueError("invalid_refresh")

        access_token = create_access_token(str(token.user_id))
        new_refresh_token, expires_at = create_refresh_token(str(token.user_id))
        token.token_hash = hash_token(new_refresh_token)
        token.expires_at = expires_at
        token.revoked_at = None
        await self.session.commit()

        expires_in = int((expires_at - datetime.now(timezone.utc)).total_seconds())
        return access_token, new_refresh_token, expires_in
