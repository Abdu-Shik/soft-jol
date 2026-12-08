"""Add booking reviews.

Revision ID: b1e3a8c72f40
Revises: a4b7c91e2d10, 9a6c421d2f10
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b1e3a8c72f40"
down_revision: Union[str, Sequence[str], None] = ("a4b7c91e2d10", "9a6c421d2f10")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "booking_reviews",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("booking_id", sa.Uuid(), nullable=False),
        sa.Column("author_id", sa.Uuid(), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.CheckConstraint("rating BETWEEN 1 AND 5", name=op.f("ck_booking_reviews_rating_range")),
        sa.ForeignKeyConstraint(["author_id"], ["users.id"], name=op.f("fk_booking_reviews_author_id_users")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_booking_reviews")),
        sa.UniqueConstraint("booking_id", name=op.f("uq_booking_reviews_booking_id")),
    )
    op.create_index(op.f("ix_booking_reviews_author_id"), "booking_reviews", ["author_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_booking_reviews_author_id"), table_name="booking_reviews")
    op.drop_table("booking_reviews")
