
import pytest

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from src.services.review_services import submit_review

from src.services.user_services import add_user
from src.services.media_services import add_media

from database.models.review_model import Review


@pytest.fixture
def review_setup(db_session):
    user = add_user(db_session, "Ishita")

    media = add_media(
        db_session,
        media_type="movie",
        title="Inception",
        genre="Sci-Fi",
        creator_name="Christopher Nolan"
    )

    return user, media


def test_submit_review_success(db_session, review_setup):
    user, media = review_setup

    review = submit_review(
        db_session,
        user_id=user.user_id,
        media_id=media.media_id,
        rating=4.5,
        review_text="Great movie"
    )

    assert review.review_id is not None
    assert review.rating == 4.5
    assert review.review_text == "Great movie"


@pytest.mark.parametrize(
    "rating",
    [0, -1, 5.1, 6, -5]
)
def test_invalid_rating(db_session, review_setup, rating):
    user, media = review_setup

    with pytest.raises(ValueError):
        submit_review(
            db_session,
            user_id=user.user_id,
            media_id=media.media_id,
            rating=rating,
            review_text="Invalid rating"
        )


@pytest.mark.parametrize("rating", [1.0, 5.0, 3.5])
def test_valid_rating_boundaries(
    db_session, review_setup, rating
):
    user, media = review_setup

    review = submit_review(
        db_session,
        user_id=user.user_id,
        media_id=media.media_id,
        rating=rating,
        review_text="Valid rating"
    )

    assert float(review.rating) == rating


def test_update_existing_review(db_session, review_setup):
    user, media = review_setup

    first_review = submit_review(
        db_session,
        user_id=user.user_id,
        media_id=media.media_id,
        rating=3.0,
        review_text="Average"
    )

    original_review_id = first_review.review_id

    updated_review = submit_review(
        db_session,
        user_id=user.user_id,
        media_id=media.media_id,
        rating=5.0,
        review_text="Excellent"
    )

    assert updated_review.review_id == original_review_id
    assert float(updated_review.rating) == 5.0
    assert updated_review.review_text == "Excellent"

    review_count = db_session.scalar(
        select(func.count()).select_from(Review)
    )

    assert review_count == 1


def test_different_users_can_review_same_media(db_session, review_setup):
    user1, media = review_setup
    user2 = add_user(db_session, "Rahul")

    submit_review(
        db_session,
        user_id=user1.user_id,
        media_id=media.media_id,
        rating=4.0,
        review_text="Good"
    )

    submit_review(
        db_session,
        user_id=user2.user_id,
        media_id=media.media_id,
        rating=5.0,
        review_text="Excellent"
    )

    review_count = db_session.scalar(
        select(func.count()).select_from(Review)
    )

    assert review_count == 2


def test_invalid_user_foreign_key(db_session, review_setup):
    _, media = review_setup

    with pytest.raises(IntegrityError):
        submit_review(
            db_session,
            user_id=9999,
            media_id=media.media_id,
            rating=4.0,
            review_text="Good"
        )

    db_session.rollback()


def test_invalid_media_foreign_key(db_session, review_setup):
    user, _ = review_setup

    with pytest.raises(IntegrityError):
        submit_review(
            db_session,
            user_id=user.user_id,
            media_id=9999,
            rating=4.0,
            review_text="Good"
        )

    db_session.rollback()
