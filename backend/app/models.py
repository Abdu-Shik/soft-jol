"""Import every module's models so Base.metadata is complete (used by Alembic)."""

from app.modules.suppliers.models import Supplier
from app.modules.users.models import User
from app.modules.messaging.models import Message
from app.modules.reviews.models import BookingReview

__all__ = ["BookingReview", "Message", "Supplier", "User"]
