import uuid
from datetime import UTC, datetime

from app.modules.messaging.models import Message


def test_message_model_has_booking_chat_fields() -> None:
    columns = Message.__table__.columns

    assert set(columns.keys()) >= {
        "booking_id",
        "sender_id",
        "text",
        "read_at",
    }
    assert columns.booking_id.type.python_type is uuid.UUID
    sender_fk = next(iter(columns.sender_id.foreign_keys))
    assert sender_fk.target_fullname == "users.id"
    assert columns.read_at.nullable


def test_message_can_be_created_unread() -> None:
    message = Message(
        booking_id=uuid.uuid4(),
        sender_id=uuid.uuid4(),
        text="Hello, what time should we meet?",
    )

    assert message.read_at is None
    assert message.text == "Hello, what time should we meet?"


def test_message_can_be_marked_read() -> None:
    read_at = datetime.now(UTC)
    message = Message(
        booking_id=uuid.uuid4(),
        sender_id=uuid.uuid4(),
        text="I will meet you at 10.",
        read_at=read_at,
    )

    assert message.read_at == read_at
