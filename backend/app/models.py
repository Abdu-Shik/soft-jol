"""Import every module's models so Base.metadata is complete (used by Alembic)."""

from app.modules.availability.models import Availability
from app.modules.listings.models import Listing
from app.modules.messaging.models import Message
from app.modules.suppliers.models import Supplier
from app.modules.users.models import User

__all__ = ["Availability", "Listing", "Message", "Supplier", "User"]