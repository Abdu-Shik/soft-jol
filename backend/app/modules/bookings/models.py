import enum
import uuid

from sqlalchemy import CheckConstraint, Enum, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class BookingStatus(enum.StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("guests > 0", name="guests_positive"),
        CheckConstraint("total_price >= 0", name="total_price_nonnegative"),
        CheckConstraint("length(currency) = 3", name="currency_length"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tourist_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    # Listing and availability records are not modeled in this backend yet.
    listing_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), index=True)
    availability_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), index=True)
    guests: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[BookingStatus] = mapped_column(
        Enum(
            BookingStatus,
            name="booking_status",
            values_callable=lambda values: [value.value for value in values],
        ),
        default=BookingStatus.PENDING,
        server_default=BookingStatus.PENDING.value,
    )
    total_price: Mapped[int] = mapped_column(nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
