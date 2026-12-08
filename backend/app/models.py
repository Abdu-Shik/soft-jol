"""Import every module's models so Base.metadata is complete (used by Alembic)."""

from app.modules.suppliers.models import Supplier
from app.modules.users.models import User
from app.modules.messaging.models import Message
from app.modules.reviews.models import BookingReview
from app.modules.payouts.models import Payout
from app.modules.charges.models import Charge
from app.modules.bookings.models import Booking

__all__ = ["Booking", "BookingReview", "Charge", "Message", "Payout", "Supplier", "User"]
