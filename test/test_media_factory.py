
import pytest

from src.media_engine.media_factory import MediaFactory
from database.models.media_model import Media


def test_create_movie():
    media = MediaFactory.create(
        media_type="movie",
        title="Inception",
        genre="Sci-Fi",
        creator_name="Christopher Nolan"
    )

    assert isinstance(media, Media)
    assert media.type == "movie"
    assert media.title == "Inception"


def test_create_song():
    media = MediaFactory.create(
        media_type="song",
        title="Perfect",
        genre="Pop",
        creator_name="Ed Sheeran"
    )

    assert media.type == "song"


def test_create_web_show():
    media = MediaFactory.create(
        media_type="web_show",
        title="Dark",
        genre="Thriller",
        creator_name="Baran bo Odar"
    )

    assert media.type == "web_show"


def test_factory_normalizes_input():
    media = MediaFactory.create(
        media_type=" MOVIE ",
        title=" Inception ",
        genre=" Sci-Fi ",
        creator_name=" Christopher Nolan "
    )

    assert media.type == "movie"
    assert media.title == "Inception"
    assert media.genre == "Sci-Fi"
    assert media.creator_name == "Christopher Nolan"


def test_invalid_media_type():
    with pytest.raises(ValueError):
        MediaFactory.create(
            media_type="documentary",
            title="Example",
            genre="Education",
            creator_name="Someone"
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("title", ""),
        ("genre", ""),
        ("creator_name", "")
    ]
)
def test_factory_rejects_empty_fields(field, value):
    data = {
        "media_type": "movie",
        "title": "Inception",
        "genre": "Sci-Fi",
        "creator_name": "Christopher Nolan"
    }

    data[field] = value

    with pytest.raises(ValueError):
        MediaFactory.create(**data)
