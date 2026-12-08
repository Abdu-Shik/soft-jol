import uuid

from app.modules.bookings.models import Booking, BookingStatus


def test_booking_links_tourist_and_listing_slot() -> None:
    columns = Booking.__table__.columns

    tourist_fk = next(iter(columns.tourist_id.foreign_keys))
    assert tourist_fk.target_fullname == "users.id"
    assert columns.listing_id.type.python_type is uuid.UUID
    assert columns.availability_id.type.python_type is uuid.UUID


def test_booking_has_guest_price_currency_and_pending_status() -> None:
    columns = Booking.__table__.columns

    assert columns.guests.type.python_type is int
    assert columns.total_price.type.python_type is int
    assert columns.currency.type.length == 3
    assert str(columns.status.server_default.arg) == BookingStatus.PENDING.value
    assert {status.value for status in BookingStatus} == {
        "pending", "confirmed", "completed", "cancelled", "disputed"
    }


def test_booking_can_be_created() -> None:
    booking = Booking(
        tourist_id=uuid.uuid4(),
        listing_id=uuid.uuid4(),
        availability_id=uuid.uuid4(),
        guests=2,
        status=BookingStatus.CONFIRMED,
        total_price=18000,
        currency="KGS",
    )

    assert booking.status is BookingStatus.CONFIRMED
    assert booking.total_price == 18000
    assert booking.currency == "KGS"
