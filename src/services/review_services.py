from database.models.review_model import Review
from sqlalchemy import select
from concurrent.futures import ThreadPoolExecutor, as_completed
from database.connection import SessionLocal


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



# def submit_bulk_reviews(session, *, user_id: int, reviews: list[dict]):
#     submitted_reviews = []

#     for review_data in reviews:
#         review = submit_review(
#             session,
#             user_id=user_id,
#             media_id=int(review_data["media_id"]),
#             rating=float(review_data["rating"]),
#             review_text=review_data["comment"]
#         )

#         submitted_reviews.append(review)

#     return submitted_reviews


def submit_single_review(user_id: int, review_data: dict):
    # each tyhraed gets its own db session

    with SessionLocal.begin() as session:
        review= submit_review(
            session,
            user_id=user_id,
            media_id=int(review_data["media_id"]),
            rating=float(review_data["rating"]),
            review_text=review_data["comment"]
        )

        return {
            "review_id": review.review_id,
            "media_id": int(review_data["media_id"])
        }



def submit_reviews_concurrently(
        user_id: int,
        reviews: list[dict],
        max_workers: int = 5
):
    results = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                submit_single_review,
                user_id,
                review
            ): review
            for review in reviews
        }

        for future in as_completed(futures):
            review_data = futures[future]

            try:
                result = future.result()

                results.append({
                    "status": "success",
                    **result
                })
            except Exception as error:
                results.append({
                    "status": "failed",
                    "media_id": review_data["media_id"],
                    "error": str(error)
                })

    return results