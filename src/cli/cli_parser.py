import argparse

def create_parser():
    parser = argparse.ArgumentParser(
        description="Media Reviewer"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )



    add_user_parser = subparsers.add_parser(
        "add-user",
        help="Add a new media item"
    )
    add_user_parser.add_argument(
        '--username',
        required=True
    )


    # get_user_parser = subparsers.add_parser(
    #     "get-user",
    #     help="Retrieve user information"
    # )

    # get_user_parser.add_argument(
    #     "--user-id",
    #     type=int,
    #     required=True
    # )
   


    add_media_parser = subparsers.add_parser(
        "add-media",
        help="Add a new media item"
    )
    add_media_parser.add_argument(
        '--type',
        choices=["movie", "song", "web-show"],
        required=True
    )
    add_media_parser.add_argument("--title", required=True)
    add_media_parser.add_argument("--genre", required=True)
    add_media_parser.add_argument("--creator", required=True)


    # List media
    subparsers.add_parser(
        "list-media",
        help="List all media"
    )

    # Search media
    search_parser = subparsers.add_parser(
        "search-media",
        help="Search media by title"
    )
    search_parser.add_argument(
        "--title",
        required=True
    )


    # Submit review
    review_parser = subparsers.add_parser(
        "review",
        help="Submit or update a review"
    )
    review_parser.add_argument(
        "--user-id",
        type=int,
        required=True
    )
    review_parser.add_argument(
        "--media-id",
        type=int,
        required=True
    )
    review_parser.add_argument(
        "--rating",
        type=float,
        required=True
    )
    review_parser.add_argument(
        "--review-text",
        required=True
    )


    # Submit bulk reviews

    bulk_review_parser = subparsers.add_parser(
        "bulk-review",
        help="Submit multiple reviews using a CSV file"
    )

    bulk_review_parser.add_argument(
        "--file",
        required=True,
        help="Path to the CSV file"
    )

    bulk_review_parser.add_argument(
        "--user-id",
        type=int,
        required=True
    )



    # Top rated 
    top_rated_parser = subparsers.add_parser(
        "top-rated",
        help="Display top-rated media"
    )
    top_rated_parser.add_argument(
        "--limit",
        type=int,
        default=10
    )



    # Recommend command
    recommend_parser = subparsers.add_parser(
        "recommend",
        help="Get personalized recommendations for a user"
    )

    recommend_parser.add_argument(
        "--user-id",
        type=int,
        required=True,
        help="ID of the user"
    )

    recommend_parser.add_argument(
        "--limit",
        type=int,
        default=8,
        help="Number of recommendations (default: 8)"
    )



    return parser