"""Initial migration

Revision ID: 6ffd64b7e744
Revises:
Create Date: 2025-10-04 17:33:44.342651
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "6ffd64b7e744"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Ensure pgcrypto extension exists (for gen_random_uuid)
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    # Add the new column with a server default
    op.add_column(
        "bookpostcomment",
        sa.Column(
            "public_id",
            sa.UUID(),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
    )

    # Create unique index
    op.create_index(
        op.f("ix_bookpostcomment_public_id"),
        "bookpostcomment",
        ["public_id"],
        unique=True,
    )


def downgrade():
    op.drop_index(op.f("ix_bookpostcomment_public_id"), table_name="bookpostcomment")
    op.drop_column("bookpostcomment", "public_id")
