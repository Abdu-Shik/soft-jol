import uuid

from sqlalchemy import UniqueConstraint

from app.modules.charges.models import Charge, ChargeStatus


def test_charge_has_booking_id_and_provider_reference() -> None:
    columns = Charge.__table__.columns

    assert columns.booking_id.type.python_type is uuid.UUID
    assert columns.provider.type.length == 100
    assert columns.provider_reference.type.length == 255
    assert any(
        {column.name for column in constraint.columns}
        == {"provider", "provider_reference"}
        for constraint in Charge.__table__.constraints
        if isinstance(constraint, UniqueConstraint)
    )


def test_charge_amount_currency_and_status_fields() -> None:
    columns = Charge.__table__.columns

    assert columns.amount.type.python_type is int
    assert columns.currency.type.length == 3
    assert str(columns.status.server_default.arg) == ChargeStatus.PENDING.value


def test_charge_can_be_created_from_provider_record() -> None:
    charge = Charge(
        booking_id=uuid.uuid4(),
        provider="examplepay",
        provider_reference="charge_123",
        amount=3500,
        currency="KGS",
        status=ChargeStatus.SUCCEEDED,
    )

    assert charge.provider_reference == "charge_123"
    assert charge.amount == 3500
    assert charge.status is ChargeStatus.SUCCEEDED
