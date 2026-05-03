from datetime import date
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Creator, Platform, Product, Video
from app.schemas.video import VideoOut
from app.services.stats import product_wb_totals


async def video_to_out(
    db: AsyncSession,
    v: Video,
    date_from: Optional[date],
    date_to: Optional[date],
) -> VideoOut:
    cr = await db.get(Creator, v.creator_id)
    pl = await db.get(Platform, v.platform_id)
    pr = await db.get(Product, v.product_id)
    cl, od, bu = await product_wb_totals(db, v.product_id, date_from, date_to)
    return VideoOut(
        id=v.id,
        creator_id=v.creator_id,
        platform_id=v.platform_id,
        product_id=v.product_id,
        url=v.url,
        publication_date=v.publication_date,
        status=v.status,
        moderation_comment=v.moderation_comment,
        manual_views=int(v.manual_views),
        views_collection_mode=v.views_collection_mode,
        created_at=v.created_at,
        creator_name=cr.full_name if cr else None,
        platform_code=pl.code if pl else None,
        wb_article=pr.wb_article if pr else None,
        clicks=cl,
        orders=od,
        buyouts=bu,
    )
