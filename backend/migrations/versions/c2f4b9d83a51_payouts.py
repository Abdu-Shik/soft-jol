"""Add supplier payouts.

Revision ID: c2f4b9d83a51
Revises: b1e3a8c72f40
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c2f4b9d83a51"
down_revision: Union[str, Sequence[str], None] = "b1e3a8c72f40"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    payout_status = sa.Enum("pending", "paid", "failed", name="payout_status")
    op.create_table(
        "payouts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("supplier_id", sa.Uuid(), nullable=False),
        sa.Column("booking_id", sa.Uuid(), nullable=False),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", payout_status, server_default="pending", nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("amount > 0", name=op.f("ck_payouts_amount_positive")),
        sa.CheckConstraint("length(currency) = 3", name=op.f("ck_payouts_currency_length")),
        sa.ForeignKeyConstraint(
            ["supplier_id"],
            ["suppliers.id"],
            name=op.f("fk_payouts_supplier_id_suppliers"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_payouts")),
        sa.UniqueConstraint("booking_id", name=op.f("uq_payouts_booking_id")),
    )
    op.create_index(op.f("ix_payouts_supplier_id"), "payouts", ["supplier_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_payouts_supplier_id"), table_name="payouts")
    op.drop_table("payouts")
    sa.Enum(name="payout_status").drop(op.get_bind(), checkfirst=True)
