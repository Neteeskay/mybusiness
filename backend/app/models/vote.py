from enum import StrEnum
from uuid import UUID

from sqlalchemy import Enum, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class VoteType(StrEnum):
    FREE = "free"
    PAID = "paid"


class Vote(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "votes"
    __table_args__ = (
        Index("ix_votes_user_event_created", "user_id", "event_id", "created_at"),
        Index("ix_votes_participant_created", "participant_id", "created_at"),
        Index("ix_votes_event_type_created", "event_id", "vote_type", "created_at"),
    )

    user_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    event_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
    )
    participant_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("participants.id", ondelete="CASCADE"),
        nullable=False,
    )
    vote_type: Mapped[VoteType] = mapped_column(
        Enum(VoteType, name="vote_type"),
        nullable=False,
    )
    weight: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    ip_hash: Mapped[str | None] = mapped_column(String(128))
    device_fingerprint_hash: Mapped[str | None] = mapped_column(String(128))
