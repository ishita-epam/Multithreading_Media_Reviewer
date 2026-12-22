
from sqlalchemy import select, func

from database.models.media_model import Media
from database.models.review_model import Review
from database.models.user_model import User

from src.media_engine.recommendation_engine import RecommendationEngine


def get_user_preferred_genres(session, user_id: int):
    """
    Calculate the user's average rating for each genre
    and return genres in descending preference order.
    """

    genre_expression = func.lower(func.trim(Media.genre))

    statement = (
        select(
            genre_expression.label("genre"),
            func.avg(Review.rating).label("user_average")
        )
        .join(Review, Review.media_id == Media.media_id)
        .where(Review.user_id == user_id)
        .group_by(genre_expression)
        .order_by(
            func.avg(Review.rating).desc(),
            genre_expression.asc()
        )
    )

    return session.execute(statement).all()


def get_genre_recommendations(
    session,
    genre: str,
    reviewed_media_ids: set[int]
):

    genre_expression = func.lower(func.trim(Media.genre))

    statement = (
        select( #  Fetch media belonging to a particular genre.
            Media,
            func.avg(Review.rating).label("average_rating"),
            func.count(Review.review_id).label("review_count")
        ) 
        .join(Review, Review.media_id == Media.media_id)
        .where(
            genre_expression == genre.strip().lower(),
            ~Media.media_id.in_(reviewed_media_ids) # Exclude media already reviewed by the user.
        )
        .group_by(Media.media_id)
        .order_by( # Rank by community average rating and review count.
            func.avg(Review.rating).desc(),
            func.count(Review.review_id).desc(),
            Media.title.asc()
        )
    )

    return session.execute(statement).all()


def get_top_rated_fallback(
    session,
    reviewed_media_ids: set[int]
):
    """
    Fetch globally top-rated media.
    Exclude media already reviewed by the user.
    """

    statement = (
        select(
            Media,
            func.avg(Review.rating).label("average_rating"),
            func.count(Review.review_id).label("review_count")
        )
        .join(Review, Review.media_id == Media.media_id)
        .where(
            ~Media.media_id.in_(reviewed_media_ids)
        )
        .group_by(Media.media_id)
        .order_by(
            func.avg(Review.rating).desc(),
            func.count(Review.review_id).desc(),
            Media.title.asc()
        )
    )

    return session.execute(statement).all()


def get_personalized_recommendations(
    session,
    user_id: int,
    limit: int = 8
):

    if session.get(User, user_id) is None:
        raise ValueError(f"User with ID {user_id} does not exist.")


    if limit <= 0:
        raise ValueError("Recommendation limit must be greater than zero.")

    # Find all media already reviewed by the user.
    reviewed_media_ids = set(
        session.scalars(
            select(Review.media_id).where(
                Review.user_id == user_id
            )
        ).all()
    )

    # Calculate the user's preferred genres.
    preferred_genre_rows = get_user_preferred_genres(
        session,
        user_id
    )

    preferred_genres = [
        row.genre for row in preferred_genre_rows
    ]

    # Candidates for the top three genres.
    genre_candidates = {}

    for genre in preferred_genres[:3]:

        genre_candidates[genre] = list(
            get_genre_recommendations(
                session,
                genre,
                reviewed_media_ids
            )
        )

    # Fetch globally top-rated candidates.
    fallback_candidates = list(
        get_top_rated_fallback(
            session,
            reviewed_media_ids
        )
    )

    # Recommendation Engine.
    return RecommendationEngine.generate_recommendations(
        preferred_genres=preferred_genres,
        genre_candidates=genre_candidates,
        fallback_candidates=fallback_candidates,
        limit=limit
    )
