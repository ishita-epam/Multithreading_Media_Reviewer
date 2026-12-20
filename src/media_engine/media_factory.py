from database.models.media_model import Media


class MediaFactory:
    TYPES = {"movie", "song", "web_show"}

    @classmethod
    def create(cls, *, media_type: str, title: str, genre: str, creator_name: str) -> Media:
        media_type = media_type.strip().lower()
        title = title.strip()
        genre = genre.strip()
        creator_name = creator_name.strip()

        if media_type not in cls.TYPES:
            raise ValueError(f"Unsupprted media type: {media_type}")
        if not title:
            raise ValueError("Media Title is required.")
        if not genre:
            raise ValueError("Genre is required.")
        if not creator_name:
            raise ValueError("Creator name is required.")
        


        return Media(type=media_type, title=title, genre=genre, creator_name=creator_name)