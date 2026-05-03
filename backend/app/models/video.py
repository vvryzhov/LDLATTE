from datetime import date, datetime
from typing import Optional

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    creator_id: Mapped[int] = mapped_column(ForeignKey("creators.id", ondelete="CASCADE"), index=True)
    platform_id: Mapped[int] = mapped_column(ForeignKey("platforms.id"), index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), index=True)
    url: Mapped[str] = mapped_column(String(2048), unique=True, index=True)
    publication_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(32), default="pending_moderation", index=True)
    moderation_comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    manual_views: Mapped[int] = mapped_column(BigInteger, default=0)
    views_collection_mode: Mapped[str] = mapped_column(String(32), default="manual")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )

    creator = relationship("Creator", back_populates="videos")
    platform = relationship("Platform", back_populates="videos")
    product = relationship("Product", back_populates="videos")
    view_updates = relationship("VideoViewUpdate", back_populates="video")
