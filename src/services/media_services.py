from database.models.media_model import Media
from database.models.review_model import Review
from src.media_engine.media_factory import MediaFactory
from sqlalchemy import select, func



def add_media(session, *, media_type: str, title: str, genre: str, creator_name: str) -> Media:
    media = MediaFactory.create(media_type=media_type, title=title, genre=genre, creator_name=creator_name)
    session.add(media)
    session.flush()
    return media


# def update_media(session)


def search_media(session, title: str) -> list[Media]:
    statement = (
            select(Media)
            .where(
                Media.title.ilike(f"%{title.strip()}%")
            )
            .order_by(Media.title)
    )
    
    return list(
        session.scalars(statement).all()
    )



def list_media(session) -> list[Media]:
    statement = select(Media).order_by(Media.title)
    return list(
        session.scalars(statement).all()
    )



def top_rated(session, limit: int = 10):
    return session.execute(
        select(
            Media,
            func.avg(Review.rating).label("average"),
            func.count(Review.rating).label("review_count"),
        )
        .join(Review, Review.media_id == Media.media_id)
        .group_by(Media.media_id)
        .order_by(
            func.avg(Review.rating).desc(),
            func.count(Review.review_id).desc(),
            Media.title
        )
        .limit(limit)
    ).all()




