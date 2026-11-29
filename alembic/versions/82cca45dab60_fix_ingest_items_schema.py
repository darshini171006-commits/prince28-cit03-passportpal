"""Fix ingest items schema to match the ORM model.

Revision ID: 82cca45dab60
Revises: d240c90ea10a
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "82cca45dab60"
down_revision: str | Sequence[str] | None = "d240c90ea10a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Existing IDs are UUID-like strings. Convert them to generated integers.
    op.add_column(
        "ingest_items",
        sa.Column("new_id", sa.Integer(), autoincrement=True, nullable=True),
    )
    op.execute(
        """
        WITH numbered AS (
            SELECT id, ROW_NUMBER() OVER (ORDER BY id) AS row_num
            FROM ingest_items
        )
        UPDATE ingest_items AS items
        SET new_id = numbered.row_num
        FROM numbered
        WHERE items.id = numbered.id
        """
    )

    op.drop_constraint("pk_ingest_items", "ingest_items", type_="primary")
    op.drop_column("ingest_items", "id")
    op.alter_column(
        "ingest_items",
        "new_id",
        new_column_name="id",
        nullable=False,
    )
    op.create_primary_key("pk_ingest_items", "ingest_items", ["id"])
    op.execute(
        sa.text("CREATE SEQUENCE IF NOT EXISTS ingest_items_id_seq OWNED BY ingest_items.id")
    )
    op.execute(
        sa.text(
            "SELECT setval('ingest_items_id_seq', "
            "COALESCE((SELECT MAX(id) FROM ingest_items), 0) + 1, false)"
        )
    )
    op.alter_column(
        "ingest_items",
        "id",
        server_default=sa.text("nextval('ingest_items_id_seq')"),
    )

    op.add_column(
        "ingest_items",
        sa.Column(
            "record",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
    )
    op.add_column(
        "ingest_items",
        sa.Column(
            "attempts",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
    )

    # Preserve any existing source value in the JSONB record.
    op.execute(
        """
        UPDATE ingest_items
        SET record = jsonb_build_object('source', source)
        WHERE record IS NULL
        """
    )
    op.alter_column("ingest_items", "record", nullable=False)
    op.drop_column("ingest_items", "source")


def downgrade() -> None:
    op.add_column(
        "ingest_items",
        sa.Column("source", sa.Text(), nullable=True),
    )
    op.execute(
        """
        UPDATE ingest_items
        SET source = COALESCE(record ->> 'source', '')
        """
    )
    op.alter_column("ingest_items", "source", nullable=False)

    op.drop_column("ingest_items", "attempts")
    op.drop_column("ingest_items", "record")

    # Restore string IDs for the previous schema.
    op.drop_constraint("pk_ingest_items", "ingest_items", type_="primary")
    op.drop_column("ingest_items", "id")
    op.add_column(
        "ingest_items",
        sa.Column("id", sa.String(length=32), nullable=True),
    )
    op.execute(
        """
        UPDATE ingest_items
        SET id = md5(random()::text || clock_timestamp()::text)
        """
    )
    op.alter_column("ingest_items", "id", nullable=False)
    op.create_primary_key("pk_ingest_items", "ingest_items", ["id"])
    op.execute("DROP SEQUENCE IF EXISTS ingest_items_id_seq")
