"""New structure

Revision ID: f49b5f1177e4
Revises: 7bb0d9262c57
Create Date: 2025-10-07 22:51:12.296025
"""

from alembic import op
import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "f49b5f1177e4"
down_revision = "7bb0d9262c57"
branch_labels = None
depends_on = None


def upgrade():
    # --- Create authorprofile table ---
    op.create_table(
        "authorprofile",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("public_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("user_public_id", sa.Uuid(), nullable=False),
        sa.Column("name", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False),
        sa.Column(
            "contact", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=False
        ),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column("profile_picture", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column("cover_photo", sqlmodel.sql.sqltypes.AutoString(), nullable=True),
        sa.Column(
            "short_bio", sqlmodel.sql.sqltypes.AutoString(length=200), nullable=True
        ),
        sa.Column(
            "location", sqlmodel.sql.sqltypes.AutoString(length=100), nullable=True
        ),
        sa.Column(
            "expertise_area",
            sqlmodel.sql.sqltypes.AutoString(length=200),
            nullable=True,
        ),
        sa.Column(
            "about_self", sqlmodel.sql.sqltypes.AutoString(length=1000), nullable=True
        ),
        sa.Column(
            "social_links", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.ForeignKeyConstraint(["user_public_id"], ["user.public_id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_authorprofile_public_id"), "authorprofile", ["public_id"], unique=True
    )
    op.create_index(
        op.f("ix_authorprofile_user_public_id"),
        "authorprofile",
        ["user_public_id"],
        unique=True,
    )

    # --- Create authorfollower table ---
    op.create_table(
        "authorfollower",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("author_public_id", sa.Uuid(), nullable=False),
        sa.Column("user_public_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["author_public_id"], ["authorprofile.public_id"]),
        sa.ForeignKeyConstraint(["user_public_id"], ["user.public_id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_authorfollower_user_public_id"),
        "authorfollower",
        ["user_public_id"],
        unique=False,
    )

    # --- Drop deprecated tables ---
    op.drop_table("userprofessionlink")
    op.drop_table("profession")

    # --- Add author_public_id to book ---
    op.add_column("book", sa.Column("author_public_id", sa.Uuid(), nullable=True))

    # Fill NULLs if authorprofile exists
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM authorprofile LIMIT 1) THEN
                UPDATE book
                SET author_public_id = (
                    SELECT public_id FROM authorprofile LIMIT 1
                )
                WHERE author_public_id IS NULL;
            END IF;
        END $$;
        """
    )

    # Add foreign key (keep nullable=True for safety)
    op.create_foreign_key(
        "fk_book_authorprofile",
        "book",
        "authorprofile",
        ["author_public_id"],
        ["public_id"],
    )

    # --- Fix bookpost.book_public_id ---
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM book LIMIT 1) THEN
                UPDATE bookpost
                SET book_public_id = (
                    SELECT public_id FROM book LIMIT 1
                )
                WHERE book_public_id IS NULL;
            END IF;
        END $$;
        """
    )

    # Keep nullable for now to prevent IntegrityError
    # You can later enforce NOT NULL when all data is consistent
    # op.alter_column("book", "author_public_id", nullable=False)
    # op.alter_column("bookpost", "book_public_id", existing_type=sa.UUID(), nullable=False)


def downgrade():
    # --- Revert book changes ---
    # Drop foreign key first
    op.drop_constraint("fk_book_authorprofile", "book", type_="foreignkey")
    op.drop_column("book", "author_public_id")

    # --- Restore old profession tables ---
    op.create_table(
        "profession",
        sa.Column("id", sa.INTEGER(), autoincrement=True, nullable=False),
        sa.Column("name", sa.VARCHAR(), autoincrement=False, nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("profession_pkey")),
    )

    op.create_table(
        "userprofessionlink",
        sa.Column("user_id", sa.INTEGER(), autoincrement=False, nullable=False),
        sa.Column("profession_id", sa.INTEGER(), autoincrement=False, nullable=False),
        sa.ForeignKeyConstraint(
            ["profession_id"],
            ["profession.id"],
            name=op.f("userprofessionlink_profession_id_fkey"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["user.id"], name=op.f("userprofessionlink_user_id_fkey")
        ),
        sa.PrimaryKeyConstraint(
            "user_id", "profession_id", name=op.f("userprofessionlink_pkey")
        ),
    )

    # --- Drop author tables ---
    op.drop_index(op.f("ix_authorfollower_user_public_id"), table_name="authorfollower")
    op.drop_table("authorfollower")
    op.drop_index(op.f("ix_authorprofile_user_public_id"), table_name="authorprofile")
    op.drop_index(op.f("ix_authorprofile_public_id"), table_name="authorprofile")
    op.drop_table("authorprofile")
