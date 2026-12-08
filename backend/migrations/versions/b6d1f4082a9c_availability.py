"""availability

Revision ID: b6d1f4082a9c
Revises: c17f20a4e8d3
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b6d1f4082a9c"
down_revision: Union[str, Sequence[str], None] = "c17f20a4e8d3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "availability",
        sa.Column("listing_id", sa.Uuid(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "capacity > 0", name=op.f("ck_availability_capacity_positive")
        ),
        sa.ForeignKeyConstraint(
            ["listing_id"],
            ["listings.id"],
            name=op.f("fk_availability_listing_id_listings"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "listing_id",
            "date",
            "start_time",
            name=op.f("pk_availability"),
        ),
    )


def downgrade() -> None:
    op.drop_table("availability")
