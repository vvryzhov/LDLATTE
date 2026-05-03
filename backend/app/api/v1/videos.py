from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.database import get_db
from app.models import Creator, Video
from app.schemas.video import VideoOut, VideoPatch, VideoRejectBody
from app.services.video_presenter import video_to_out
from app.tasks.jobs import notify_creator_video_approved, notify_creator_video_rejected

router = APIRouter(prefix="/videos", tags=["videos"])


@router.get("", response_model=list[VideoOut])
async def list_videos(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    status_filter: Optional[str] = Query(None, alias="status"),
    creator_id: Optional[int] = None,
    platform_id: Optional[int] = None,
    product_id: Optional[int] = None,
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    skip: int = 0,
    limit: int = 100,
):
    q = select(Video).offset(skip).limit(limit).order_by(Video.id.desc())
    if status_filter:
        q = q.where(Video.status == status_filter)
    if creator_id:
        q = q.where(Video.creator_id == creator_id)
    if platform_id:
        q = q.where(Video.platform_id == platform_id)
    if product_id:
        q = q.where(Video.product_id == product_id)
    r = await db.execute(q)
    rows = list(r.scalars().all())
    out: list[VideoOut] = []
    for v in rows:
        out.append(await video_to_out(db, v, date_from, date_to))
    return out


@router.get("/{video_id}", response_model=VideoOut)
async def get_video(
    video_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
):
    r = await db.execute(select(Video).where(Video.id == video_id))
    v = r.scalar_one_or_none()
    if not v:
        raise HTTPException(status_code=404, detail="Not found")
    return await video_to_out(db, v, date_from, date_to)


@router.patch("/{video_id}", response_model=VideoOut)
async def patch_video(
    video_id: int,
    body: VideoPatch,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Video).where(Video.id == video_id))
    v = r.scalar_one_or_none()
    if not v:
        raise HTTPException(status_code=404, detail="Not found")
    data = body.model_dump(exclude_unset=True)
    for k, val in data.items():
        setattr(v, k, val)
    await db.commit()
    await db.refresh(v)
    return await video_to_out(db, v, None, None)


@router.post("/{video_id}/approve", response_model=VideoOut)
async def approve_video(
    video_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Video).where(Video.id == video_id))
    v = r.scalar_one_or_none()
    if not v:
        raise HTTPException(status_code=404, detail="Not found")
    v.status = "approved"
    await db.commit()
    await db.refresh(v)
    cr = await db.get(Creator, v.creator_id)
    if cr:
        notify_creator_video_approved.delay(int(cr.telegram_id), v.id)
    return await video_to_out(db, v, None, None)


@router.post("/{video_id}/reject", response_model=VideoOut)
async def reject_video(
    video_id: int,
    body: VideoRejectBody,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Video).where(Video.id == video_id))
    v = r.scalar_one_or_none()
    if not v:
        raise HTTPException(status_code=404, detail="Not found")
    v.status = "rejected"
    v.moderation_comment = body.reason
    await db.commit()
    await db.refresh(v)
    cr = await db.get(Creator, v.creator_id)
    if cr:
        notify_creator_video_rejected.delay(int(cr.telegram_id), v.id, body.reason)
    return await video_to_out(db, v, None, None)


@router.post("/{video_id}/archive", response_model=VideoOut)
async def archive_video(
    video_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Video).where(Video.id == video_id))
    v = r.scalar_one_or_none()
    if not v:
        raise HTTPException(status_code=404, detail="Not found")
    v.status = "archived"
    await db.commit()
    await db.refresh(v)
    return await video_to_out(db, v, None, None)
