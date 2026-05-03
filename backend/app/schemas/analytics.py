from datetime import date
from typing import Optional

from pydantic import BaseModel


class SummaryFilters(BaseModel):
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    creator_id: Optional[int] = None
    platform_id: Optional[int] = None
    product_id: Optional[int] = None
    video_status: Optional[str] = None


class SummaryOut(BaseModel):
    total_creators: int
    active_creators: int
    videos_in_period: int
    clicks: int
    orders: int
    buyouts: int
    view_to_click_cr: Optional[float]
    click_to_order_cr: Optional[float]
    order_to_buyout_cr: Optional[float]


class AnalyticsRow(BaseModel):
    creator_id: int
    creator_name: str
    wb_article: str
    product_title: str
    videos_count: int
    views: int
    clicks: int
    orders: int
    buyouts: int
    cr_views_clicks: Optional[float]
    cr_clicks_orders: Optional[float]
    cr_orders_buyouts: Optional[float]
