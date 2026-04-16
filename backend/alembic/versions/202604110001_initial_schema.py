"""initial schema

Revision ID: 202604110001
Revises:
Create Date: 2026-04-11 18:00:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "202604110001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    user_role = postgresql.ENUM("USER", "ORGANIZER", "ADMIN", name="user_role", create_type=False)
    event_status = postgresql.ENUM("DRAFT", "ACTIVE", "FINISHED", "ARCHIVED", name="event_status", create_type=False)
    vote_type = postgresql.ENUM("FREE", "PAID", name="vote_type", create_type=False)
    payment_provider = postgresql.ENUM("MOCK", "STRIPE", "YOOKASSA", name="payment_provider", create_type=False)
    payment_status = postgresql.ENUM("PENDING", "SUCCEEDED", "FAILED", "CANCELED", "REFUNDED", name="payment_status", create_type=False)
    transaction_type = postgresql.ENUM("PURCHASE", "SPEND", "REFUND", "BONUS", name="transaction_type", create_type=False)

    user_role.create(op.get_bind(), checkfirst=True)
    event_status.create(op.get_bind(), checkfirst=True)
    vote_type.create(op.get_bind(), checkfirst=True)
    payment_provider.create(op.get_bind(), checkfirst=True)
    payment_status.create(op.get_bind(), checkfirst=True)
    transaction_type.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("device_fingerprint_hash", sa.String(length=128), nullable=True),
        sa.Column("free_vote_balance", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("last_free_vote_grant_date", sa.Date(), nullable=True),
        sa.Column("paid_vote_balance", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
    )
    op.create_index("ix_users_phone", "users", ["phone"], unique=True)
    op.create_index("ix_users_role", "users", ["role"], unique=False)

    op.create_table(
        "events",
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", event_status, nullable=False),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("branding", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_events")),
    )
    op.create_index("ix_events_end_at", "events", ["end_at"], unique=False)
    op.create_index("ix_events_status_start_at", "events", ["status", "start_at"], unique=False)

    op.create_table(
        "refresh_tokens",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_refresh_tokens_user_id_users"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_refresh_tokens")),
    )
    op.create_index("ix_refresh_tokens_token_hash", "refresh_tokens", ["token_hash"], unique=True)
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"], unique=False)

    op.create_table(
        "nominations",
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_nominations_event_id_events"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_nominations")),
    )
    op.create_index("ix_nominations_event_id", "nominations", ["event_id"], unique=False)

    op.create_table(
        "voting_rules",
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("free_votes_per_period", sa.Integer(), nullable=False),
        sa.Column("free_vote_period_hours", sa.Integer(), nullable=False),
        sa.Column("max_free_votes_per_user", sa.Integer(), nullable=False),
        sa.Column("paid_vote_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("paid_vote_weight", sa.Integer(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_voting_rules_event_id_events"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_voting_rules")),
    )
    op.create_index("ix_voting_rules_event_id", "voting_rules", ["event_id"], unique=True)

    op.create_table(
        "participants",
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("nomination_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("photo_url", sa.String(length=512), nullable=True),
        sa.Column("video_url", sa.String(length=512), nullable=True),
        sa.Column("free_votes", sa.BigInteger(), nullable=False),
        sa.Column("paid_votes", sa.BigInteger(), nullable=False),
        sa.Column("total_votes", sa.BigInteger(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_participants_event_id_events"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["nomination_id"], ["nominations.id"], name=op.f("fk_participants_nomination_id_nominations"), ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_participants")),
    )
    op.create_index("ix_participants_event_nomination", "participants", ["event_id", "nomination_id"], unique=False)
    op.create_index("ix_participants_total_votes", "participants", ["event_id", "total_votes"], unique=False)

    op.create_table(
        "payments",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider", payment_provider, nullable=False),
        sa.Column("status", payment_status, nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("votes_purchased", sa.Integer(), nullable=False),
        sa.Column("external_payment_id", sa.String(length=128), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_payments_user_id_users"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_payments")),
    )
    op.create_index("ix_payments_external_payment_id", "payments", ["external_payment_id"], unique=True)
    op.create_index("ix_payments_user_status", "payments", ["user_id", "status"], unique=False)

    op.create_table(
        "transactions",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("payment_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("transaction_type", transaction_type, nullable=False),
        sa.Column("votes_delta", sa.Integer(), nullable=False),
        sa.Column("balance_after", sa.Integer(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["payment_id"], ["payments.id"], name=op.f("fk_transactions_payment_id_payments"), ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_transactions_user_id_users"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_transactions")),
    )
    op.create_index("ix_transactions_user_created", "transactions", ["user_id", "created_at"], unique=False)

    op.create_table(
        "votes",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("participant_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vote_type", vote_type, nullable=False),
        sa.Column("weight", sa.Integer(), nullable=False),
        sa.Column("ip_hash", sa.String(length=128), nullable=True),
        sa.Column("device_fingerprint_hash", sa.String(length=128), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_votes_event_id_events"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["participant_id"], ["participants.id"], name=op.f("fk_votes_participant_id_participants"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_votes_user_id_users"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_votes")),
    )
    op.create_index("ix_votes_event_type_created", "votes", ["event_id", "vote_type", "created_at"], unique=False)
    op.create_index("ix_votes_participant_created", "votes", ["participant_id", "created_at"], unique=False)
    op.create_index("ix_votes_user_event_created", "votes", ["user_id", "event_id", "created_at"], unique=False)

    op.create_table(
        "antifraud_events",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("event_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("ip_hash", sa.String(length=128), nullable=True),
        sa.Column("device_fingerprint_hash", sa.String(length=128), nullable=True),
        sa.Column("reason", sa.String(length=255), nullable=False),
        sa.Column("severity", sa.Integer(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name=op.f("fk_antifraud_events_event_id_events"), ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name=op.f("fk_antifraud_events_user_id_users"), ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_antifraud_events")),
    )
    op.create_index("ix_antifraud_device_created", "antifraud_events", ["device_fingerprint_hash", "created_at"], unique=False)
    op.create_index("ix_antifraud_event_ip_created", "antifraud_events", ["event_id", "ip_hash", "created_at"], unique=False)
    op.create_index("ix_antifraud_user_created", "antifraud_events", ["user_id", "created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_antifraud_user_created", table_name="antifraud_events")
    op.drop_index("ix_antifraud_event_ip_created", table_name="antifraud_events")
    op.drop_index("ix_antifraud_device_created", table_name="antifraud_events")
    op.drop_table("antifraud_events")
    op.drop_index("ix_votes_user_event_created", table_name="votes")
    op.drop_index("ix_votes_participant_created", table_name="votes")
    op.drop_index("ix_votes_event_type_created", table_name="votes")
    op.drop_table("votes")
    op.drop_index("ix_transactions_user_created", table_name="transactions")
    op.drop_table("transactions")
    op.drop_index("ix_payments_user_status", table_name="payments")
    op.drop_index("ix_payments_external_payment_id", table_name="payments")
    op.drop_table("payments")
    op.drop_index("ix_participants_total_votes", table_name="participants")
    op.drop_index("ix_participants_event_nomination", table_name="participants")
    op.drop_table("participants")
    op.drop_index("ix_voting_rules_event_id", table_name="voting_rules")
    op.drop_table("voting_rules")
    op.drop_index("ix_nominations_event_id", table_name="nominations")
    op.drop_table("nominations")
    op.drop_index("ix_refresh_tokens_user_id", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_token_hash", table_name="refresh_tokens")
    op.drop_table("refresh_tokens")
    op.drop_index("ix_events_status_start_at", table_name="events")
    op.drop_index("ix_events_end_at", table_name="events")
    op.drop_table("events")
    op.drop_index("ix_users_role", table_name="users")
    op.drop_index("ix_users_phone", table_name="users")
    op.drop_table("users")

    sa.Enum(name="transaction_type").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="payment_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="payment_provider").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="vote_type").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="event_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="user_role").drop(op.get_bind(), checkfirst=True)
