from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WbStatsDaily(Base):
    __tablename__ = "wb_stats_daily"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), index=True)
    stat_date: Mapped[date] = mapped_column(Date, index=True)
    clicks: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    orders: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    buyouts: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    data_status: Mapped[str] = mapped_column(String(32), default="ok")
    raw_payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )

    product = relationship("Product", back_populates="wb_stats")
