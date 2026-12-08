"""Add provider charges.

Revision ID: d3a5c0e94b62
Revises: c2f4b9d83a51
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d3a5c0e94b62"
down_revision: Union[str, Sequence[str], None] = "c2f4b9d83a51"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    charge_status = sa.Enum("pending", "succeeded", "failed", name="charge_status")
    op.create_table(
        "charges",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("booking_id", sa.Uuid(), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("provider_reference", sa.String(length=255), nullable=False),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", charge_status, server_default="pending", nullable=False),
        sa.CheckConstraint("amount > 0", name=op.f("ck_charges_amount_positive")),
        sa.CheckConstraint("length(currency) = 3", name=op.f("ck_charges_currency_length")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_charges")),
        sa.UniqueConstraint(
            "provider",
            "provider_reference",
            name=op.f("uq_charges_provider"),
        ),
    )
    op.create_index(op.f("ix_charges_booking_id"), "charges", ["booking_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_charges_booking_id"), table_name="charges")
    op.drop_table("charges")
    sa.Enum(name="charge_status").drop(op.get_bind(), checkfirst=True)
