"""Add encrypted password to users.

Revision ID: 202605170003
Revises: 202605170002
Create Date: 2026-05-17 04:15:00
"""

from alembic import op

revision = "202605170003"
down_revision = "202605170002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS password VARCHAR(120)")


def downgrade() -> None:
    op.execute("ALTER TABLE users DROP COLUMN IF EXISTS password")
