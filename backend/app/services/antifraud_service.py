from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_value
from app.db.redis import get_redis
from app.models.antifraud import AntifraudEvent


class AntifraudService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.redis = get_redis()

    def _minute_bucket(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%d%H%M")

    def _day_bucket(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%d")

    async def issue_captcha(self) -> str:
        token = str(uuid4())
        await self.redis.setex(f"captcha:{token}", settings.CAPTCHA_TTL_SECONDS, "1")
        return token

    async def verify_captcha(self, token: str) -> bool:
        key = f"captcha:{token}"
        exists = await self.redis.get(key)
        if not exists:
            return False
        await self.redis.delete(key)
        return True

    async def check_vote(
        self,
        user_id: UUID,
        event_id: UUID,
        ip_address: str | None,
        device_fingerprint: str | None,
        captcha_token: str | None,
    ) -> None:
        ip_hash = hash_value(ip_address)
        device_hash = hash_value(device_fingerprint)
        minute_bucket = self._minute_bucket()
        day_bucket = self._day_bucket()

        if ip_hash:
            ip_minute_key = f"af:vote:ip:{ip_hash}:{minute_bucket}"
            ip_day_key = f"af:vote:ip:{ip_hash}:{day_bucket}"
            ip_minute_count = await self.redis.incr(ip_minute_key)
            if ip_minute_count == 1:
                await self.redis.expire(ip_minute_key, 60)
            ip_day_count = await self.redis.incr(ip_day_key)
            if ip_day_count == 1:
                await self.redis.expire(ip_day_key, 86400)

            if ip_minute_count > settings.VOTE_RATE_LIMIT_PER_MINUTE:
                await self._log_event(user_id, event_id, ip_hash, device_hash, "too_many_votes_ip", 2)
                if not (captcha_token and await self.verify_captcha(captcha_token)):
                    raise ValueError("captcha_required")

            if ip_day_count > settings.VOTE_IP_DAILY_LIMIT:
                await self._log_event(user_id, event_id, ip_hash, device_hash, "ip_daily_limit", 3)
                raise ValueError("ip_daily_limit")

            ip_users_key = f"af:ip-users:{ip_hash}:{day_bucket}"
            await self.redis.sadd(ip_users_key, str(user_id))
            await self.redis.expire(ip_users_key, 86400)
            ip_users_count = await self.redis.scard(ip_users_key)
            if ip_users_count > settings.MASS_IP_UNIQUE_USERS_LIMIT:
                await self._log_event(user_id, event_id, ip_hash, device_hash, "mass_ip_users", 3)
                raise ValueError("mass_ip_users")

        if device_hash:
            device_day_key = f"af:vote:device:{device_hash}:{day_bucket}"
            device_day_count = await self.redis.incr(device_day_key)
            if device_day_count == 1:
                await self.redis.expire(device_day_key, 86400)
            if device_day_count > settings.VOTE_DEVICE_DAILY_LIMIT:
                await self._log_event(user_id, event_id, ip_hash, device_hash, "device_daily_limit", 3)
                raise ValueError("device_daily_limit")

    async def _log_event(
        self,
        user_id: UUID,
        event_id: UUID,
        ip_hash: str | None,
        device_hash: str | None,
        reason: str,
        severity: int,
    ) -> None:
        event = AntifraudEvent(
            user_id=user_id,
            event_id=event_id,
            ip_hash=ip_hash,
            device_fingerprint_hash=device_hash,
            reason=reason,
            severity=severity,
        )
        self.session.add(event)
        await self.session.commit()
