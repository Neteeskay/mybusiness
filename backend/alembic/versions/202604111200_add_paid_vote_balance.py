"""add paid vote balance

Revision ID: 202604111200
Revises: 202604110001
Create Date: 2026-04-11 12:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "202604111200"
down_revision = "202604110001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("users")}
    if "paid_vote_balance" in columns:
        return
    op.add_column("users", sa.Column("paid_vote_balance", sa.Integer(), nullable=False, server_default="0"))
    op.alter_column("users", "paid_vote_balance", server_default=None)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("users")}
    if "paid_vote_balance" not in columns:
        return
    op.drop_column("users", "paid_vote_balance")
