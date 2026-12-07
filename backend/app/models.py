"""Import every module's models so Base.metadata is complete (used by Alembic)."""

from app.modules.users.models import User
from app.modules.messaging.models import Message

__all__ = ["Message", "User"]
