from datetime import date
from typing import Optional, Tuple

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product, Video, WbStatsDaily


async def product_wb_totals(
    session: AsyncSession,
    product_id: int,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> Tuple[int, int, int]:
    q = select(
        func.coalesce(func.sum(WbStatsDaily.clicks), 0),
        func.coalesce(func.sum(WbStatsDaily.orders), 0),
        func.coalesce(func.sum(WbStatsDaily.buyouts), 0),
    ).where(WbStatsDaily.product_id == product_id)
    if date_from is not None:
        q = q.where(WbStatsDaily.stat_date >= date_from)
    if date_to is not None:
        q = q.where(WbStatsDaily.stat_date <= date_to)
    row = (await session.execute(q)).one()
    return int(row[0]), int(row[1]), int(row[2])


async def creator_aggregate(
    session: AsyncSession,
    creator_id: int,
    date_from: Optional[date],
    date_to: Optional[date],
) -> Tuple[int, int, int, int, int]:
    """videos_count, views_sum, clicks, orders, buyouts for period on publications / WB stats."""
    vf = [Video.creator_id == creator_id]
    if date_from is not None:
        vf.append(Video.publication_date >= date_from)
    if date_to is not None:
        vf.append(Video.publication_date <= date_to)
    v_count = await session.scalar(select(func.count(Video.id)).where(and_(*vf)))
    views_sum = await session.scalar(
        select(func.coalesce(func.sum(Video.manual_views), 0)).where(and_(*vf))
    )
    sub_products = select(Product.id).where(Product.creator_id == creator_id).scalar_subquery()
    q = select(
        func.coalesce(func.sum(WbStatsDaily.clicks), 0),
        func.coalesce(func.sum(WbStatsDaily.orders), 0),
        func.coalesce(func.sum(WbStatsDaily.buyouts), 0),
    ).where(WbStatsDaily.product_id.in_(sub_products))
    if date_from:
        q = q.where(WbStatsDaily.stat_date >= date_from)
    if date_to:
        q = q.where(WbStatsDaily.stat_date <= date_to)
    row = (await session.execute(q)).one()
    return int(v_count or 0), int(views_sum or 0), int(row[0]), int(row[1]), int(row[2])


def cr_pct(num: float, den: float) -> Optional[float]:
    if den <= 0:
        return None
    return round(num / den * 100.0, 2)
