from database.models.review_model import Review
from sqlalchemy import select

def submit_review(session, *, user_id: int, media_id: int, rating: float, review_text: str) -> Review:
    if not 1.0 <= rating <= 5.0:
        raise ValueError("Rating must be between 1 and 5")

    # Checking if review exists for the media by the user
    review = session.scalar(
        select(Review).where(
            Review.user_id == user_id,
            Review.media_id == media_id
        )
    )

    if review is None:
        review = Review(user_id=user_id, media_id=media_id)
        session.add(review)

    review.rating = rating
    review.review_text = review_text
    session.flush()

    return review



def submit_bulk_reviews(session, *, user_id: int, reviews: list[dict]):
    submitted_reviews = []

    for review_data in reviews:
        review = submit_review(
            session,
            user_id=user_id,
            media_id=int(review_data["media_id"]),
            rating=float(review_data["rating"]),
            review_text=review_data["comment"]
        )

        submitted_reviews.append(review)

    return submitted_reviews
