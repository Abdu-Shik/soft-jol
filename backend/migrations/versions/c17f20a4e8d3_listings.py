"""listings

Revision ID: c17f20a4e8d3
Revises: a4b7c91e2d10
Create Date: 2026-12-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "c17f20a4e8d3"
down_revision: Union[str, Sequence[str], None] = "a4b7c91e2d10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "listings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("supplier_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "photos",
            postgresql.ARRAY(sa.String(length=2048)),
            server_default="{}",
            nullable=False,
        ),
        sa.Column("latitude", sa.Numeric(precision=9, scale=6), nullable=False),
        sa.Column("longitude", sa.Numeric(precision=9, scale=6), nullable=False),
        sa.Column("region", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column(
            "price_rules",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="{}",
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
        sa.CheckConstraint(
            "latitude >= -90 AND latitude <= 90",
            name=op.f("ck_listings_latitude_range"),
        ),
        sa.CheckConstraint(
            "longitude >= -180 AND longitude <= 180",
            name=op.f("ck_listings_longitude_range"),
        ),
        sa.ForeignKeyConstraint(
            ["supplier_id"],
            ["suppliers.id"],
            name=op.f("fk_listings_supplier_id_suppliers"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_listings")),
    )
    op.create_index(
        op.f("ix_listings_supplier_id"), "listings", ["supplier_id"], unique=False
    )
    op.create_index(
        op.f("ix_listings_region"), "listings", ["region"], unique=False
    )
    op.create_index(
        op.f("ix_listings_category"), "listings", ["category"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_listings_category"), table_name="listings")
    op.drop_index(op.f("ix_listings_region"), table_name="listings")
    op.drop_index(op.f("ix_listings_supplier_id"), table_name="listings")
    op.drop_table("listings")
