from sqlalchemy import inspect

from app.modules.suppliers.models import Supplier, SupplierVerificationStatus
from app.modules.users.models import User


def test_supplier_profile_is_one_to_one_with_user() -> None:
    relationship = inspect(User).relationships.supplier

    assert relationship.uselist is False
    assert Supplier.__table__.c.user_id.unique is True


def test_supplier_verification_starts_pending() -> None:
    column = Supplier.__table__.c.verification_status

    assert column.server_default is not None
    assert str(column.server_default.arg) == SupplierVerificationStatus.PENDING.value
