
import pytest

from sqlalchemy.exc import IntegrityError

from src.services.media_services import (
    add_media,
    search_media,
    list_media,
    top_rated
)

from src.services.user_services import add_user
from src.services.review_services import submit_review

from database.models.media_model import Media


def create_test_media(session, title="Inception"):
    return add_media(
        session,
        media_type="movie",
        title=title,
        genre="Sci-Fi",
        creator_name="Christopher Nolan"
    )


def test_add_media_success(db_session):
    media = create_test_media(db_session)

    assert media.media_id is not None
    assert media.title == "Inception"
    assert media.type == "movie"


def test_add_media_invalid_type(db_session):
    with pytest.raises(ValueError):
        add_media(
            db_session,
            media_type="documentary",
            title="Example",
            genre="Education",
            creator_name="Someone"
        )


def test_add_duplicate_media(db_session):
    create_test_media(db_session)

    with pytest.raises(IntegrityError):
        create_test_media(db_session)

    db_session.rollback()


def test_list_media(db_session):
    create_test_media(db_session, "Inception")
    create_test_media(db_session, "Interstellar")

    media_list = list_media(db_session)

    assert len(media_list) == 2
    assert [media.title for media in media_list] == [
        "Inception",
        "Interstellar"
    ]


def test_list_media_empty_database(db_session):
    assert list_media(db_session) == []


def test_search_media(db_session):
    create_test_media(db_session, "Inception")
    create_test_media(db_session, "Interstellar")
    create_test_media(db_session, "The Dark Knight")

    results = search_media(db_session, "Inter")

    assert len(results) == 1
    assert results[0].title == "Interstellar"


def test_search_media_case_insensitive(db_session):
    create_test_media(db_session, "Inception")

    results = search_media(db_session, "inception")

    assert len(results) == 1


def test_search_media_no_match(db_session):
    create_test_media(db_session)

    results = search_media(db_session, "Titanic")

    assert results == []


def test_top_rated(db_session):
    user = add_user(db_session, "Ishita")

    inception = create_test_media(db_session, "Inception")
    interstellar = create_test_media(db_session, "Interstellar")

    submit_review(
        db_session,
        user_id=user.user_id,
        media_id=inception.media_id,
        rating=5.0,
        review_text="Excellent"
    )

    submit_review(
        db_session,
        user_id=user.user_id,
        media_id=interstellar.media_id,
        rating=3.0,
        review_text="Good"
    )

    results = top_rated(db_session)

    assert len(results) == 2

    # Each result contains:
    # (Media object, average rating, review count)

    assert results[0][0].title == "Inception"
    assert float(results[0][1]) == 5.0
    assert results[0][2] == 1


def test_top_rated_excludes_unreviewed_media(db_session):
    create_test_media(db_session, "Inception")

    results = top_rated(db_session)

    assert results == []


def test_top_rated_limit(db_session):
    user = add_user(db_session, "Ishita")

    for i in range(3):
        media = create_test_media(db_session, f"Movie {i}")

        submit_review(
            db_session,
            user_id=user.user_id,
            media_id=media.media_id,
            rating=float(i + 3),
            review_text="Good"
        )

    results = top_rated(db_session, limit=2)

    assert len(results) == 2
