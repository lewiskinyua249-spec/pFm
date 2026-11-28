"""Add password reset tokens and session versions.

Revision ID: 71e820c58a1f
Revises: 51c8bfae04d3
Create Date: 2026-11-28 09:50:00.000000
"""
from alembic import op
import sqlalchemy as sa


revision = "71e820c58a1f"
down_revision = "51c8bfae04d3"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "users",
        sa.Column("password_reset_token_hash", sa.String(length=64))
    )
    op.add_column(
        "users",
        sa.Column("password_reset_expires_at", sa.DateTime())
    )
    op.add_column(
        "users",
        sa.Column("password_reset_sent_at", sa.DateTime())
    )
    op.add_column(
        "users",
        sa.Column(
            "session_version",
            sa.Integer(),
            nullable=False,
            server_default="1"
        )
    )
    op.create_index(
        "ix_users_password_reset_token_hash",
        "users",
        ["password_reset_token_hash"],
        unique=False
    )


def downgrade():
    op.drop_index(
        "ix_users_password_reset_token_hash",
        table_name="users"
    )
    op.drop_column("users", "session_version")
    op.drop_column("users", "password_reset_sent_at")
    op.drop_column("users", "password_reset_expires_at")
    op.drop_column("users", "password_reset_token_hash")
