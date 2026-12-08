import uuid
from datetime import date, time
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.modules.listings.models import Listing


class Availability(Base):
    """A bookable time slot and its capacity for a listing."""

    __tablename__ = "availability"
    __table_args__ = (
        CheckConstraint("capacity > 0", name="capacity_positive"),
    )

    listing_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("listings.id", ondelete="CASCADE"), primary_key=True
    )
    date: Mapped[date] = mapped_column(Date, primary_key=True)
    start_time: Mapped[time] = mapped_column(Time, primary_key=True)
    capacity: Mapped[int] = mapped_column(Integer)

    listing: Mapped["Listing"] = relationship(back_populates="availability")
