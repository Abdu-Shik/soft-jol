"""suppliers

Revision ID: a4b7c91e2d10
Revises: d52673dd6fbe
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a4b7c91e2d10"
down_revision: Union[str, Sequence[str], None] = "d52673dd6fbe"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    verification_status = sa.Enum(
        "pending", "verified", "rejected", name="supplier_verification_status"
    )
    op.create_table(
        "suppliers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "verification_status",
            verification_status,
            server_default="pending",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_suppliers_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_suppliers")),
    )
    op.create_index(
        op.f("ix_suppliers_user_id"), "suppliers", ["user_id"], unique=True
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_suppliers_user_id"), table_name="suppliers")
    op.drop_table("suppliers")
    sa.Enum(name="supplier_verification_status").drop(op.get_bind(), checkfirst=True)
