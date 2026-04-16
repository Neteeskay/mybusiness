from uuid import UUID

from sqlalchemy import BigInteger, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Participant(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "participants"
    __table_args__ = (
        Index("ix_participants_event_nomination", "event_id", "nomination_id"),
        Index("ix_participants_total_votes", "event_id", "total_votes"),
    )

    event_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
    )
    nomination_id: Mapped[UUID | None] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("nominations.id", ondelete="SET NULL"),
    )
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    photo_url: Mapped[str | None] = mapped_column(String(512))
    video_url: Mapped[str | None] = mapped_column(String(512))
    free_votes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    paid_votes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    total_votes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
