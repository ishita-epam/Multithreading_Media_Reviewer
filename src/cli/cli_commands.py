from database.connection import SessionLocal
from src.services.media_services import add_media, list_media, search_media, top_rated
# from src.services.review_services import submit_review, submit_bulk_reviews
from src.services.review_services import submit_review, submit_reviews_concurrently
# from src.services.user_services import add_user, get_user
from src.services.user_services import add_user
from src.services.recommendation_service import get_personalized_recommendations
from src.utils.csv_reader import read_reviews



def execute_command(args):
    if args.command == "add-user":
        with SessionLocal.begin() as session:
            user = add_user(
                session,
                name=args.username
            )

        print("User added successfully!")
        print(f"User name: {user.name}")


    # elif args.command == "get-user":

    #     with SessionLocal() as session:
    #         user = get_user(session, args.user_id)

    #         if user is None:
    #             print(f"User with ID {args.user_id} not found.")
    #             return

    #     print("User Details")
    #     print(f"User ID: {user.user_id}")
    #     print(f"Username: {user.name}")

    elif args.command == "add-media":

        with SessionLocal.begin() as session:
            media = add_media(
                session,
                media_type=args.type,
                title=args.title,
                genre=args.genre,
                creator_name=args.creator
            )

        print(f"Media added successfully!")
        print(f"Media ID: {media.media_id}")
        print(f"Title: {media.title}")
        print(f"Type: {media.type}")
        print(f"Genre: {media.genre}")
        print(f"Creator: {media.creator_name}")

    elif args.command == "list-media":

        with SessionLocal() as session:
            media_list = list_media(session)

            for media in media_list:
                print(
                    f"{media.media_id} | "
                    f"{media.title} | "
                    f"{media.type} | "
                    f"{media.genre} | "
                    f"{media.creator_name}"
                )

    elif args.command == "search-media":

        with SessionLocal() as session:
            results = search_media(session, args.title)

            for media in results:
                print(f"{media.media_id} | {media.title}")

    elif args.command == "review":

        with SessionLocal.begin() as session:
            review = submit_review(
                session,
                user_id=args.user_id,
                media_id=args.media_id,
                rating=args.rating,
                review_text=args.review_text
            )

            print("Review submitted successfully!")
            print(f"Review ID: {review.review_id}")
    
    # elif args.command == "bulk-review":

    #     reviews = read_reviews(args.file)

    #     with SessionLocal.begin() as session:
    #         submitted_reviews = submit_bulk_reviews(
    #             session,
    #             user_id=args.user_id,
    #             reviews=reviews
    #         )

    #     print(f"Successfully submitted {len(submitted_reviews)} reviews!")

    elif args.command == "bulk-review":
        reviews = read_reviews(args.file)

        results = submit_reviews_concurrently(
            user_id=args.user_id,
            reviews=reviews,
            max_workers=5
        )

        successful = sum(
            result["status"] == "success"
            for result in results
        )
        failed = len(results) - successful

        print(f"Total reviews: {len(results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")

        for result in results:
            if result["status"] == "failed":
                print(
                    f"Media ID {result['media_id']}: "
                    f"{result['error']}"
                )

    elif args.command == "top-rated":

        with SessionLocal() as session:
            results = top_rated(session, args.limit)

            for media, average, review_count in results:
                print(
                    f"{media.title} | "
                    f"Average rating: {average:.1f} | "
                    f"Reviews: {review_count}"
                )


    
    elif args.command == "recommend":

        with SessionLocal() as session:

            recommendations = get_personalized_recommendations(
                session=session,
                user_id=args.user_id,
                limit=args.limit
            )

        if not recommendations:
            print("No recommendations available for this user.")
            return

        print("\n" + "=" * 55)
        print(f" PERSONALIZED RECOMMENDATIONS FOR USER {args.user_id}")
        print("=" * 55)

        for index, recommendation in enumerate(
            recommendations,
            start=1
        ):

            media = recommendation["media"]

            print(f"\n{index}. {media.title}")
            print(f"   Type: {media.type}")
            print(f"   Genre: {media.genre}")
            print(
                f"   Average Rating: "
                f"{recommendation['average_rating']:.2f}/5"
            )
            print(
                f"   Total Reviews: "
                f"{recommendation['review_count']}"
            )
            print(f"   Recommendation Source: {recommendation['source']}")

        print("\n" + "=" * 55)
        print(f"Total recommendations: {len(recommendations)}")

