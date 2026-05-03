from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class VideoOut(BaseModel):
    id: int
    creator_id: int
    platform_id: int
    product_id: int
    url: str
    publication_date: date
    status: str
    moderation_comment: Optional[str]
    manual_views: int
    views_collection_mode: str
    created_at: datetime
    # optional joined
    creator_name: Optional[str] = None
    platform_code: Optional[str] = None
    wb_article: Optional[str] = None
    clicks: Optional[int] = None
    orders: Optional[int] = None
    buyouts: Optional[int] = None

    model_config = {"from_attributes": True}


class VideoPatch(BaseModel):
    url: Optional[str] = None
    publication_date: Optional[date] = None
    platform_id: Optional[int] = None
    product_id: Optional[int] = None
    manual_views: Optional[int] = None
    status: Optional[str] = None
    moderation_comment: Optional[str] = None


class VideoRejectBody(BaseModel):
    reason: str = Field(min_length=1, max_length=2000)


class VideoCreateBot(BaseModel):
    telegram_id: int
    url: str = Field(min_length=8, max_length=2048)
    platform_code: Optional[str] = None
    wb_article: str = Field(min_length=1, max_length=64)
    publication_date: date
    manual_views: Optional[int] = 0
    product_title: Optional[str] = None
