
import pytest

from database.models.user_model import User
from database.models.media_model import Media
from database.models.review_model import Review

from src.services.recommendation_service import (
    get_user_preferred_genres,
    get_genre_recommendations,
    get_top_rated_fallback,
    get_personalized_recommendations,
)



def create_user(db_session, user_id):
    user = User(
        user_id=user_id,
        name=f"user_{user_id}",
    )
    db_session.add(user)
    db_session.flush()
    return user


def create_media(db_session, media_id, title, genre):
    media = Media(
        media_id=media_id,
        title=title,
        genre=genre,
        type="movie",
        creator_name=f"Creator {media_id}",
    )
    db_session.add(media)
    db_session.flush()
    return media


def create_review(db_session, user_id, media_id, rating):
    review = Review(
        user_id=user_id,
        media_id=media_id,
        rating=rating,
        review_text="Test review",
    )
    db_session.add(review)
    db_session.flush()
    return review


def create_test_data(db_session):
    """
    User 1 has reviewed three genres.

    Sci-Fi average = 5.0
    Drama average = 4.0
    Action average = 3.0

    Other users provide community ratings.
    """

    for user_id in range(1, 4):
        create_user(db_session, user_id)

    create_media(db_session, 1, "Sci-Fi Watched", "Sci-Fi")
    create_media(db_session, 2, "Sci-Fi Candidate", "sci-fi")
    create_media(db_session, 3, "Drama Watched", "Drama")
    create_media(db_session, 4, "Drama Candidate", "drama")
    create_media(db_session, 5, "Action Watched", "Action")
    create_media(db_session, 6, "Action Candidate", "Action")
    create_media(db_session, 7, "Romance Candidate", "Romance")

    # User 1's personal ratings.
    create_review(db_session, 1, 1, 5.0)
    create_review(db_session, 1, 3, 4.0)
    create_review(db_session, 1, 5, 3.0)

    # Community ratings for candidates.
    create_review(db_session, 2, 2, 4.5)
    create_review(db_session, 3, 2, 5.0)

    create_review(db_session, 2, 4, 4.0)
    create_review(db_session, 3, 4, 4.5)

    create_review(db_session, 2, 6, 4.5)
    create_review(db_session, 3, 6, 4.0)

    create_review(db_session, 2, 7, 5.0)
    create_review(db_session, 3, 7, 4.5)


# ==================================================
# 1. PREFERRED GENRE TESTS
# ==================================================

def test_get_user_preferred_genres(db_session):
    create_test_data(db_session)

    results = get_user_preferred_genres(db_session, 1)

    genres = [row.genre for row in results]

    assert genres == ["sci-fi", "drama", "action"]


def test_preferred_genres_sorted_by_average_rating(db_session):
    create_test_data(db_session)

    results = get_user_preferred_genres(db_session, 1)

    averages = [float(row.user_average) for row in results]

    assert averages == sorted(averages, reverse=True)


def test_user_without_reviews_has_no_preferred_genres(db_session):
    create_user(db_session, 1)

    results = get_user_preferred_genres(db_session, 1)

    assert results == []


# ==================================================
# 2. GENRE RECOMMENDATION TESTS
# ==================================================

def test_get_genre_recommendations(db_session):
    create_test_data(db_session)

    results = get_genre_recommendations(
        db_session,
        "Sci-Fi",
        {1},
    )

    ids = [row[0].media_id for row in results]

    assert ids == [2]


def test_already_reviewed_media_is_excluded(db_session):
    create_test_data(db_session)

    results = get_genre_recommendations(
        db_session,
        "Sci-Fi",
        {1, 2},
    )

    assert results == []


def test_genre_matching_is_case_insensitive(db_session):
    create_test_data(db_session)

    results = get_genre_recommendations(
        db_session,
        "SCI-FI",
        {1},
    )

    assert len(results) == 1
    assert results[0][0].media_id == 2


def test_genre_matching_ignores_spaces(db_session):
    create_user(db_session, 1)
    create_user(db_session, 2)

    create_media(db_session, 1, "Space Movie", " Sci-Fi ")
    create_review(db_session, 2, 1, 4.5)

    results = get_genre_recommendations(
        db_session,
        "  sci-fi  ",
        set(),
    )

    assert len(results) == 1
    assert results[0][0].media_id == 1


def test_media_without_reviews_is_excluded(db_session):
    create_user(db_session, 1)

    create_media(db_session, 1, "Unreviewed Movie", "Sci-Fi")

    results = get_genre_recommendations(
        db_session,
        "Sci-Fi",
        set(),
    )

    assert results == []


def test_genre_candidates_ranked_by_average_rating(db_session):
    create_test_data(db_session)

    results = get_genre_recommendations(
        db_session,
        "Sci-Fi",
        {1},
    )

    assert results[0][0].media_id == 2
    assert float(results[0].average_rating) == pytest.approx(4.75)
    assert results[0].review_count == 2


def test_empty_reviewed_ids_returns_all_eligible_media(db_session):
    create_user(db_session, 1)
    create_user(db_session, 2)

    create_media(db_session, 1, "Movie A", "Sci-Fi")
    create_media(db_session, 2, "Movie B", "Sci-Fi")

    create_review(db_session, 2, 1, 4.0)
    create_review(db_session, 2, 2, 5.0)

    results = get_genre_recommendations(
        db_session,
        "Sci-Fi",
        set(),
    )

    assert len(results) == 2


# ==================================================
# 3. GLOBAL FALLBACK TESTS
# ==================================================

def test_top_rated_fallback(db_session):
    create_test_data(db_session)

    results = get_top_rated_fallback(
        db_session,
        {1, 3, 5},
    )

    ids = [row[0].media_id for row in results]

    assert 1 not in ids
    assert 3 not in ids
    assert 5 not in ids

    assert ids[0] == 7


def test_fallback_excludes_reviewed_media(db_session):
    create_test_data(db_session)

    results = get_top_rated_fallback(
        db_session,
        {2, 4, 6, 7},
    )

    ids = [row[0].media_id for row in results]

    assert not {2, 4, 6, 7}.intersection(ids)


def test_fallback_excludes_unreviewed_media(db_session):
    create_user(db_session, 1)
    create_media(db_session, 1, "No Reviews", "Sci-Fi")

    results = get_top_rated_fallback(
        db_session,
        set(),
    )

    assert results == []


# ==================================================
# 4. COMPLETE RECOMMENDATION TESTS
# ==================================================

def test_personalized_recommendations(db_session):
    create_test_data(db_session)

    results = get_personalized_recommendations(
        db_session,
        user_id=1,
        limit=5,
    )

    assert len(results) > 0
    assert len(results) <= 5


def test_recommendations_never_include_reviewed_media(db_session):
    create_test_data(db_session)

    results = get_personalized_recommendations(
        db_session,
        user_id=1,
        limit=8,
    )

    recommended_ids = {
        item["media"].media_id for item in results
    }

    assert not {1, 3, 5}.intersection(recommended_ids)


def test_recommendations_contain_no_duplicates(db_session):
    create_test_data(db_session)

    results = get_personalized_recommendations(
        db_session,
        user_id=1,
        limit=8,
    )

    ids = [item["media"].media_id for item in results]

    assert len(ids) == len(set(ids))


def test_recommendation_limit_is_respected(db_session):
    create_test_data(db_session)

    results = get_personalized_recommendations(
        db_session,
        user_id=1,
        limit=2,
    )

    assert len(results) <= 2


@pytest.mark.parametrize("limit", [0, -1, -10])
def test_invalid_limit_raises_value_error(db_session, limit):
    create_test_data(db_session)

    with pytest.raises(ValueError):
        get_personalized_recommendations(
            db_session,
            user_id=1,
            limit=limit,
        )


def test_user_without_reviews_gets_global_fallback(db_session):
    create_test_data(db_session)

    create_user(db_session, 4)

    results = get_personalized_recommendations(
        db_session,
        user_id=4,
        limit=5,
    )

    assert results
    assert all(
        item["source"] == "Top-rated fallback"
        for item in results
    )


def test_nonexistent_user_raises_value_error(db_session):
    create_test_data(db_session)

    with pytest.raises(ValueError, match="does not exist"):
        get_personalized_recommendations(
            db_session,
            user_id=999,
        )


def test_no_eligible_recommendations_returns_empty_list(db_session):
    create_user(db_session, 1)
    create_user(db_session, 2)

    create_media(db_session, 1, "Movie A", "Sci-Fi")
    create_media(db_session, 2, "Movie B", "Drama")

    create_review(db_session, 1, 1, 5.0)
    create_review(db_session, 1, 2, 4.0)

    create_review(db_session, 2, 1, 4.5)
    create_review(db_session, 2, 2, 4.5)

    results = get_personalized_recommendations(
        db_session,
        user_id=1,
        limit=8,
    )

    assert results == []


def test_fewer_candidates_than_limit(db_session):
    create_user(db_session, 1)
    create_user(db_session, 2)

    create_media(db_session, 1, "Movie A", "Sci-Fi")
    create_media(db_session, 2, "Movie B", "Drama")

    create_review(db_session, 2, 1, 4.5)
    create_review(db_session, 2, 2, 4.0)

    results = get_personalized_recommendations(
        db_session,
        user_id=1,
        limit=8,
    )

    assert len(results) == 2
