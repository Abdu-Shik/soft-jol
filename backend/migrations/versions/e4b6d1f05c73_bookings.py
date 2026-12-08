"""Add tourist bookings.

Revision ID: e4b6d1f05c73
Revises: d3a5c0e94b62
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e4b6d1f05c73"
down_revision: Union[str, Sequence[str], None] = "d3a5c0e94b62"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    booking_status = sa.Enum(
        "pending", "confirmed", "completed", "cancelled", "disputed",
        name="booking_status",
    )
    op.create_table(
        "bookings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tourist_id", sa.Uuid(), nullable=False),
        sa.Column("listing_id", sa.Uuid(), nullable=False),
        sa.Column("availability_id", sa.Uuid(), nullable=False),
        sa.Column("guests", sa.Integer(), nullable=False),
        sa.Column("status", booking_status, server_default="pending", nullable=False),
        sa.Column("total_price", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.CheckConstraint("guests > 0", name=op.f("ck_bookings_guests_positive")),
        sa.CheckConstraint(
            "total_price >= 0", name=op.f("ck_bookings_total_price_nonnegative")
        ),
        sa.CheckConstraint(
            "length(currency) = 3", name=op.f("ck_bookings_currency_length")
        ),
        sa.ForeignKeyConstraint(
            ["tourist_id"], ["users.id"], name=op.f("fk_bookings_tourist_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_bookings")),
    )
    op.create_index(op.f("ix_bookings_tourist_id"), "bookings", ["tourist_id"])
    op.create_index(op.f("ix_bookings_listing_id"), "bookings", ["listing_id"])
    op.create_index(op.f("ix_bookings_availability_id"), "bookings", ["availability_id"])
    op.create_foreign_key(
        op.f("fk_booking_reviews_booking_id_bookings"),
        "booking_reviews",
        "bookings",
        ["booking_id"],
        ["id"],
    )
    op.create_foreign_key(
        op.f("fk_payouts_booking_id_bookings"),
        "payouts",
        "bookings",
        ["booking_id"],
        ["id"],
    )
    op.create_foreign_key(
        op.f("fk_charges_booking_id_bookings"),
        "charges",
        "bookings",
        ["booking_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        op.f("fk_charges_booking_id_bookings"), "charges", type_="foreignkey"
    )
    op.drop_constraint(
        op.f("fk_payouts_booking_id_bookings"), "payouts", type_="foreignkey"
    )
    op.drop_constraint(
        op.f("fk_booking_reviews_booking_id_bookings"),
        "booking_reviews",
        type_="foreignkey",
    )
    op.drop_index(op.f("ix_bookings_availability_id"), table_name="bookings")
    op.drop_index(op.f("ix_bookings_listing_id"), table_name="bookings")
    op.drop_index(op.f("ix_bookings_tourist_id"), table_name="bookings")
    op.drop_table("bookings")
    sa.Enum(name="booking_status").drop(op.get_bind(), checkfirst=True)
