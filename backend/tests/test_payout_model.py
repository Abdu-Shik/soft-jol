import uuid
from datetime import UTC, datetime

from app.modules.payouts.models import Payout, PayoutStatus


def test_payout_has_supplier_and_unique_booking() -> None:
    columns = Payout.__table__.columns

    supplier_fk = next(iter(columns.supplier_id.foreign_keys))
    assert supplier_fk.target_fullname == "suppliers.id"
    assert columns.booking_id.unique is True
    assert columns.booking_id.type.python_type is uuid.UUID


def test_payout_uses_minor_units_currency_and_pending_default() -> None:
    columns = Payout.__table__.columns

    assert columns.amount.type.python_type is int
    assert columns.currency.type.length == 3
    assert str(columns.status.server_default.arg) == PayoutStatus.PENDING.value


def test_payout_can_be_created_and_marked_paid() -> None:
    paid_at = datetime.now(UTC)
    payout = Payout(
        supplier_id=uuid.uuid4(),
        booking_id=uuid.uuid4(),
        amount=12500,
        currency="KGS",
        status=PayoutStatus.PAID,
        paid_at=paid_at,
    )

    assert payout.amount == 12500
    assert payout.currency == "KGS"
    assert payout.status is PayoutStatus.PAID
    assert payout.paid_at == paid_at
