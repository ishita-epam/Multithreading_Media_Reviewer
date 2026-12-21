
import pytest

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from database.connection import Base

# Import models so SQLAlchemy registers all tables.
from database.models.user_model import User
from database.models.media_model import Media
from database.models.review_model import Review


@pytest.fixture
def db_session():
    # Create a separate in-memory database for each test.
    engine = create_engine("sqlite:///:memory:")

    # Enable foreign key constraints in SQLite.
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Create all database tables.
    Base.metadata.create_all(engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    session = TestingSessionLocal()

    yield session

    # Clean up after each test.
    session.close()
    Base.metadata.drop_all(engine)
    engine.dispose()
