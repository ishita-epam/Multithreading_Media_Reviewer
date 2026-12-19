from database.connection import Base, engine

# Import all models so SQLAlchemy registers their tables
from database.models.user_model import User
from database.models.media_model import Media
from database.models.review_model import Review


def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")


if __name__ == "__main__":
    initialize_database()