from datetime import datetime, timezone
from sqlalchemy import Integer, String, DateTime, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from database.connection import Base


class Media(Base):
    __tablename__ = "media"

    __table_args__ = (
        CheckConstraint(
            "type IN ('movie', 'song', 'web_show')",
            name="check_media_type"
        ),
        UniqueConstraint(
            "title",
            "type",
            "creator_name"
        )
    )

    media_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    title: Mapped[str] = mapped_column(
        String(1000),
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    genre: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    creator_name: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )


