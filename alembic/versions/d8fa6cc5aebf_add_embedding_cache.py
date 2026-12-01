"""add embedding_cache

Revision ID: d8fa6cc5aebf
Revises: 55ccbf270fc8
Create Date: 2026-12-01 13:40:50.640682

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d8fa6cc5aebf"
down_revision: str | Sequence[str] | None = "55ccbf270fc8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Create the embedding cache table.
    op.create_table(
        "embedding_cache",
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=80), nullable=False),
        sa.Column("dims", sa.Integer(), nullable=False),
        sa.Column("vector", postgresql.ARRAY(sa.REAL()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint(
            "sha256",
            "model",
            "dims",
            name=op.f("pk_embedding_cache"),
        ),
    )

    op.alter_column(
        "ingest_items",
        "status",
        existing_type=sa.VARCHAR(length=32),
        type_=sa.String(length=10),
        existing_nullable=False,
        existing_server_default=sa.text("'queued'::character varying"),
    )

    # Indexes may already exist in databases with an earlier schema state.
    # IF NOT EXISTS prevents DuplicateTableError during migration.
    op.execute("CREATE INDEX IF NOT EXISTS ix_ingest_items_job_id ON ingest_items (job_id)")

    op.execute("CREATE INDEX IF NOT EXISTS ix_ingest_items_status ON ingest_items (status)")

    op.alter_column(
        "parse_failures",
        "created_at",
        existing_type=postgresql.TIMESTAMP(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=False,
        existing_server_default=sa.text("CURRENT_TIMESTAMP"),
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.alter_column(
        "parse_failures",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        type_=postgresql.TIMESTAMP(),
        existing_nullable=False,
        existing_server_default=sa.text("CURRENT_TIMESTAMP"),
    )

    op.alter_column(
        "ingest_items",
        "status",
        existing_type=sa.String(length=10),
        type_=sa.VARCHAR(length=32),
        existing_nullable=False,
        existing_server_default=sa.text("'queued'::character varying"),
    )

    op.drop_table("embedding_cache")
