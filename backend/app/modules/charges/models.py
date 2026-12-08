import enum
import uuid

from sqlalchemy import CheckConstraint, Enum, String, Uuid, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ChargeStatus(enum.StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class Charge(Base):
    __tablename__ = "charges"
    __table_args__ = (
        CheckConstraint("amount > 0", name="amount_positive"),
        CheckConstraint("length(currency) = 3", name="currency_length"),
        UniqueConstraint("provider", "provider_reference"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # Booking records are not modeled in this backend yet, so booking_id cannot be an FK.
    booking_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), index=True)
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    provider_reference: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[int] = mapped_column(nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[ChargeStatus] = mapped_column(
        Enum(
            ChargeStatus,
            name="charge_status",
            values_callable=lambda values: [value.value for value in values],
        ),
        default=ChargeStatus.PENDING,
        server_default=ChargeStatus.PENDING.value,
    )
