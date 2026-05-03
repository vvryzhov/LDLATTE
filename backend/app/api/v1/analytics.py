from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Creator, Product, Video, WbStatsDaily
from app.schemas.analytics import AnalyticsRow, SummaryOut
from app.services.stats import cr_pct, product_wb_totals
from app.services.video_presenter import video_to_out

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=SummaryOut)
async def analytics_summary(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    creator_id: Optional[int] = Query(None),
    platform_id: Optional[int] = Query(None),
    product_id: Optional[int] = Query(None),
    video_status: Optional[str] = Query(None),
):
    total_creators = await db.scalar(select(func.count(Creator.id))) or 0
    active_creators = await db.scalar(select(func.count(Creator.id)).where(Creator.status == "active")) or 0

    vf = []
    if creator_id:
        vf.append(Video.creator_id == creator_id)
    if platform_id:
        vf.append(Video.platform_id == platform_id)
    if product_id:
        vf.append(Video.product_id == product_id)
    if video_status:
        vf.append(Video.status == video_status)
    if date_from:
        vf.append(Video.publication_date >= date_from)
    if date_to:
        vf.append(Video.publication_date <= date_to)

    if vf:
        videos_in_period = await db.scalar(select(func.count(Video.id)).where(and_(*vf))) or 0
        views_sum = (
            await db.scalar(select(func.coalesce(func.sum(Video.manual_views), 0)).where(and_(*vf))) or 0
        )
    else:
        videos_in_period = await db.scalar(select(func.count(Video.id))) or 0
        views_sum = await db.scalar(select(func.coalesce(func.sum(Video.manual_views), 0))) or 0

    wf = []
    if date_from:
        wf.append(WbStatsDaily.stat_date >= date_from)
    if date_to:
        wf.append(WbStatsDaily.stat_date <= date_to)
    if product_id:
        wf.append(WbStatsDaily.product_id == product_id)
    elif creator_id:
        sub = select(Product.id).where(Product.creator_id == creator_id).scalar_subquery()
        wf.append(WbStatsDaily.product_id.in_(sub))

    q_agg = select(
        func.coalesce(func.sum(WbStatsDaily.clicks), 0),
        func.coalesce(func.sum(WbStatsDaily.orders), 0),
        func.coalesce(func.sum(WbStatsDaily.buyouts), 0),
    )
    if wf:
        q_agg = q_agg.where(and_(*wf))
    row = (await db.execute(q_agg)).one()
    clicks, orders, buyouts = int(row[0]), int(row[1]), int(row[2])

    return SummaryOut(
        total_creators=int(total_creators),
        active_creators=int(active_creators),
        videos_in_period=int(videos_in_period),
        clicks=clicks,
        orders=orders,
        buyouts=buyouts,
        view_to_click_cr=cr_pct(float(clicks), float(views_sum or 0)),
        click_to_order_cr=cr_pct(float(orders), float(clicks)),
        order_to_buyout_cr=cr_pct(float(buyouts), float(orders)),
    )


@router.get("/creators", response_model=list[AnalyticsRow])
async def analytics_creators(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
):
    r = await db.execute(select(Creator))
    creators = list(r.scalars().all())
    out: list[AnalyticsRow] = []
    for c in creators:
        prows = (await db.execute(select(Product).where(Product.creator_id == c.id))).scalars().all()
        for p in prows:
            pv = await db.scalar(select(func.count(Video.id)).where(Video.product_id == p.id)) or 0
            views_sum = (
                await db.scalar(
                    select(func.coalesce(func.sum(Video.manual_views), 0)).where(Video.product_id == p.id)
                )
                or 0
            )
            cl, od, bu = await product_wb_totals(db, p.id, date_from, date_to)
            out.append(
                AnalyticsRow(
                    creator_id=c.id,
                    creator_name=c.full_name,
                    wb_article=p.wb_article,
                    product_title=p.title,
                    videos_count=int(pv),
                    views=int(views_sum),
                    clicks=cl,
                    orders=od,
                    buyouts=bu,
                    cr_views_clicks=cr_pct(float(cl), float(views_sum)),
                    cr_clicks_orders=cr_pct(float(od), float(cl)),
                    cr_orders_buyouts=cr_pct(float(bu), float(od)),
                )
            )
    return out


@router.get("/videos")
async def analytics_videos(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = 0,
    limit: int = 100,
):
    r = await db.execute(select(Video).offset(skip).limit(limit).order_by(Video.id.desc()))
    rows = list(r.scalars().all())
    return [await video_to_out(db, v, date_from, date_to) for v in rows]


@router.get("/products", response_model=list[AnalyticsRow])
async def analytics_products(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
):
    return await analytics_creators(db, _, date_from, date_to)
