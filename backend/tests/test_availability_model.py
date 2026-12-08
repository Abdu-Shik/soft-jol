from sqlalchemy import CheckConstraint, Date, Integer, Time, inspect

from app.core.db import Base
from app.modules.availability.models import Availability


def test_availability_is_registered_in_metadata() -> None:
    assert Base.metadata.tables["availability"] is Availability.__table__


def test_availability_uses_listing_date_and_start_time_as_primary_key() -> None:
    primary_key = inspect(Availability).primary_key

    assert [column.name for column in primary_key] == [
        "listing_id",
        "date",
        "start_time",
    ]


def test_availability_belongs_to_listing() -> None:
    foreign_key = next(iter(Availability.__table__.c.listing_id.foreign_keys))

    assert foreign_key.target_fullname == "listings.id"
    assert foreign_key.ondelete == "CASCADE"


def test_availability_has_expected_slot_fields() -> None:
    table = Availability.__table__

    assert isinstance(table.c.date.type, Date)
    assert isinstance(table.c.start_time.type, Time)
    assert isinstance(table.c.capacity.type, Integer)
    assert all(not column.nullable for column in table.c)


def test_availability_capacity_must_be_positive() -> None:
    constraints = {
        str(constraint.sqltext)
        for constraint in Availability.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    }

    assert "capacity > 0" in constraints
