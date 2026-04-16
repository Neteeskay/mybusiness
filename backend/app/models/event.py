from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class EventStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    FINISHED = "finished"
    ARCHIVED = "archived"


class Event(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_status_start_at", "status", "start_at"),
        Index("ix_events_end_at", "end_at"),
    )

    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[EventStatus] = mapped_column(
        Enum(EventStatus, name="event_status"),
        default=EventStatus.DRAFT,
        nullable=False,
    )
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    branding: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    nominations: Mapped[list["Nomination"]] = relationship(
        back_populates="event",
        cascade="all, delete-orphan",
    )
    voting_rules: Mapped["VotingRules"] = relationship(
        back_populates="event",
        cascade="all, delete-orphan",
        uselist=False,
    )


class Nomination(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "nominations"
    __table_args__ = (
        Index("ix_nominations_event_id", "event_id"),
    )

    event_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)

    event: Mapped[Event] = relationship(back_populates="nominations")


class VotingRules(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "voting_rules"
    __table_args__ = (
        Index("ix_voting_rules_event_id", "event_id", unique=True),
    )

    event_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
    )
    free_votes_per_period: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    free_vote_period_hours: Mapped[int] = mapped_column(Integer, default=24, nullable=False)
    max_free_votes_per_user: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    paid_vote_price: Mapped[float] = mapped_column(Numeric(12, 2), default=10, nullable=False)
    paid_vote_weight: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    event: Mapped[Event] = relationship(back_populates="voting_rules")
