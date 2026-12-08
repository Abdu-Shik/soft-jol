import uuid

from sqlalchemy import CheckConstraint

from app.modules.reviews.models import BookingReview


def test_review_has_unique_booking_and_user_author() -> None:
    columns = BookingReview.__table__.columns

    assert columns.booking_id.unique is True
    assert columns.booking_id.type.python_type is uuid.UUID
    author_fk = next(iter(columns.author_id.foreign_keys))
    assert author_fk.target_fullname == "users.id"


def test_review_rating_is_limited_to_one_through_five() -> None:
    constraints = [c for c in BookingReview.__table__.constraints if isinstance(c, CheckConstraint)]
    assert any("rating BETWEEN 1 AND 5" in str(constraint.sqltext) for constraint in constraints)


def test_review_can_be_created_with_rating_and_text() -> None:
    review = BookingReview(
        booking_id=uuid.uuid4(),
        author_id=uuid.uuid4(),
        rating=5,
        text="Excellent experience.",
    )

    assert review.rating == 5
    assert review.text == "Excellent experience."
