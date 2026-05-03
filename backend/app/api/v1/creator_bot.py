"""
Внутренние endpoints для Telegram-бота (защита X-Bot-Token).
"""

from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import verify_bot_token
from app.database import get_db
from app.models import Creator, Platform, Video
from app.schemas.creator import CreatorRegisterBot
from app.schemas.video import VideoCreateBot
from app.services.product_service import find_or_create_product
from app.services.stats import creator_aggregate, cr_pct
from app.services.video_presenter import video_to_out
from app.tasks.jobs import notify_creator_generic
from app.utils.url_platform import detect_platform_code, get_platform_id_by_code

router = APIRouter(prefix="/bot", tags=["bot"], dependencies=[Depends(verify_bot_token)])


@router.post("/register")
async def bot_register(body: CreatorRegisterBot, db: Annotated[AsyncSession, Depends(get_db)]):
    r = await db.execute(select(Creator).where(Creator.telegram_id == body.telegram_id))
    existing = r.scalar_one_or_none()
    if existing:
        for k, v in body.model_dump(exclude={"telegram_id"}).items():
            setattr(existing, k, v)
        await db.commit()
        await db.refresh(existing)
        return {"creator_id": existing.id, "status": existing.status}
    c = Creator(
        telegram_id=body.telegram_id,
        telegram_username=body.telegram_username,
        full_name=body.full_name,
        phone=body.phone,
        email=body.email,
        consent_personal_data=body.consent_personal_data,
        status="pending",
    )
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return {"creator_id": c.id, "status": c.status}


@router.post("/videos")
async def bot_create_video(body: VideoCreateBot, db: Annotated[AsyncSession, Depends(get_db)]):
    r = await db.execute(select(Creator).where(Creator.telegram_id == body.telegram_id))
    cr = r.scalar_one_or_none()
    if not cr:
        raise HTTPException(status_code=404, detail="Creator not registered")
    if cr.status != "active":
        raise HTTPException(status_code=403, detail="Creator not active")

    dup = await db.scalar(select(Video.id).where(Video.url == body.url.strip()))
    if dup:
        raise HTTPException(status_code=400, detail="Duplicate URL")

    code = body.platform_code or detect_platform_code(body.url)
    if not code:
        raise HTTPException(status_code=400, detail="Cannot detect platform; specify platform_code")
    pid = await get_platform_id_by_code(db, code)
    if not pid:
        raise HTTPException(status_code=400, detail="Unknown platform")

    prod = await find_or_create_product(
        db,
        cr.id,
        body.wb_article.strip(),
        title=body.product_title,
    )
    v = Video(
        creator_id=cr.id,
        platform_id=pid,
        product_id=prod.id,
        url=body.url.strip(),
        publication_date=body.publication_date,
        status="pending_moderation",
        manual_views=body.manual_views or 0,
        views_collection_mode="manual",
    )
    db.add(v)
    await db.commit()
    await db.refresh(v)
    notify_creator_generic.delay(int(cr.telegram_id), f"Ролик отправлен на модерацию (ID {v.id}).")
    return {"video_id": v.id, "status": v.status}


@router.get("/creators/{telegram_id}/videos")
async def bot_list_videos(
    telegram_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
):
    r = await db.execute(select(Creator).where(Creator.telegram_id == telegram_id))
    cr = r.scalar_one_or_none()
    if not cr:
        raise HTTPException(status_code=404, detail="Creator not found")
    r2 = await db.execute(select(Video).where(Video.creator_id == cr.id).order_by(Video.id.desc()))
    rows = list(r2.scalars().all())
    return [await video_to_out(db, v, date_from, date_to) for v in rows]


@router.get("/creators/{telegram_id}/stats")
async def bot_stats(
    telegram_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
):
    r = await db.execute(select(Creator).where(Creator.telegram_id == telegram_id))
    cr = r.scalar_one_or_none()
    if not cr:
        raise HTTPException(status_code=404, detail="Creator not found")
    vc, vs, cl, od, bu = await creator_aggregate(db, cr.id, date_from, date_to)
    return {
        "creator_id": cr.id,
        "videos_count": vc,
        "views": vs,
        "clicks": cl,
        "orders": od,
        "buyouts": bu,
        "cr_views_to_clicks": cr_pct(float(cl), float(vs)),
        "cr_clicks_to_orders": cr_pct(float(od), float(cl)),
        "cr_orders_to_buyouts": cr_pct(float(bu), float(od)),
    }


@router.get("/platforms")
async def bot_platforms(db: Annotated[AsyncSession, Depends(get_db)]):
    r = await db.execute(select(Platform))
    return [{"id": p.id, "code": p.code, "name": p.name} for p in r.scalars().all()]
