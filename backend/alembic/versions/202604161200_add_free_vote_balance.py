"""add free vote balance

Revision ID: 202604161200
Revises: 202604111200
Create Date: 2026-04-16 12:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "202604161200"
down_revision = "202604111200"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("users")}

    if "free_vote_balance" not in columns:
        op.add_column("users", sa.Column("free_vote_balance", sa.Integer(), nullable=False, server_default="1"))
        op.alter_column("users", "free_vote_balance", server_default=None)

    if "last_free_vote_grant_date" not in columns:
        op.add_column("users", sa.Column("last_free_vote_grant_date", sa.Date(), nullable=True))
        op.execute("UPDATE users SET last_free_vote_grant_date = CURRENT_DATE WHERE last_free_vote_grant_date IS NULL")


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("users")}

    if "last_free_vote_grant_date" in columns:
        op.drop_column("users", "last_free_vote_grant_date")
    if "free_vote_balance" in columns:
        op.drop_column("users", "free_vote_balance")
