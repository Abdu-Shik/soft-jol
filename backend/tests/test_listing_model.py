from sqlalchemy import CheckConstraint, Numeric, inspect
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

from app.core.db import Base
from app.modules.listings.models import Listing
from app.modules.suppliers.models import Supplier


def test_listing_is_registered_in_metadata() -> None:
    assert Base.metadata.tables["listings"] is Listing.__table__


def test_listing_belongs_to_supplier() -> None:
    assert Listing.__table__.c.supplier_id.foreign_keys
    assert inspect(Supplier).relationships.listings.mapper.class_ is Listing
    assert inspect(Listing).relationships.supplier.mapper.class_ is Supplier


def test_listing_has_documented_content_fields() -> None:
    table = Listing.__table__

    assert isinstance(table.c.photos.type, ARRAY)
    assert isinstance(table.c.latitude.type, Numeric)
    assert isinstance(table.c.longitude.type, Numeric)
    assert isinstance(table.c.price_rules.type, JSONB)
    assert all(
        field in table.c
        for field in (
            "title",
            "description",
            "photos",
            "latitude",
            "longitude",
            "region",
            "category",
            "price_rules",
        )
    )


def test_listing_coordinates_have_valid_ranges() -> None:
    constraints = {
        str(constraint.sqltext)
        for constraint in Listing.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert "latitude >= -90 AND latitude <= 90" in constraints
    assert "longitude >= -180 AND longitude <= 180" in constraints
