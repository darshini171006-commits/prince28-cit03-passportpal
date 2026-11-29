"""Set default for ingest item status."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "94eeb404fc34"
down_revision: str | Sequence[str] | None = "82cca45dab60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "ingest_items",
        "status",
        existing_type=sa.String(length=10),
        server_default="queued",
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "ingest_items",
        "status",
        existing_type=sa.String(length=10),
        server_default=None,
        existing_nullable=False,
    )
