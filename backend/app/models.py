"""Import every module's models so Base.metadata is complete (used by Alembic)."""

from app.modules.suppliers.models import Supplier
from app.modules.users.models import User

__all__ = ["Supplier", "User"]
