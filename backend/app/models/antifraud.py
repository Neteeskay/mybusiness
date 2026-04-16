from uuid import UUID

from sqlalchemy import ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class AntifraudEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "antifraud_events"
    __table_args__ = (
        Index("ix_antifraud_user_created", "user_id", "created_at"),
        Index("ix_antifraud_event_ip_created", "event_id", "ip_hash", "created_at"),
        Index("ix_antifraud_device_created", "device_fingerprint_hash", "created_at"),
    )

    user_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
    )
    event_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("events.id", ondelete="SET NULL"),
    )
    ip_hash: Mapped[str | None] = mapped_column(String(128))
    device_fingerprint_hash: Mapped[str | None] = mapped_column(String(128))
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    severity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
