from datetime import datetime, timezone
from sqlalchemy import Integer, String, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from database.connection import Base


class Review(Base):
    __tablename__ = "reviews"


    __table_args__ = (
        CheckConstraint(
            "rating BETWEEN 1.0 AND 5.0",
            name="check_rating"
        ),
        UniqueConstraint(
            "media_id",
            "user_id",
            name="unique_user_media_review"
        ),
    )

    review_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id"),
        nullable=False
    )

    media_id: Mapped[int] = mapped_column(
        ForeignKey("media.media_id"),
        nullable=False
    )

    review_text: Mapped[str] = mapped_column(
        String(2000)
    )

    rating: Mapped[float] = mapped_column(
        Numeric(2, 1),
        nullable=False
    )


    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
