from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Creator, Product, Video, WbStatsDaily
from app.schemas.creator import CreatorOut, CreatorPatch
from app.services.stats import product_wb_totals

router = APIRouter(prefix="/creators", tags=["creators"])


@router.get("", response_model=list[CreatorOut])
async def list_creators(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    status_filter: Optional[str] = Query(None, alias="status"),
    skip: int = 0,
    limit: int = 100,
):
    q = select(Creator).offset(skip).limit(limit)
    if status_filter:
        q = q.where(Creator.status == status_filter)
    r = await db.execute(q)
    return list(r.scalars().all())


@router.get("/{creator_id}", response_model=CreatorOut)
async def get_creator(
    creator_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Creator).where(Creator.id == creator_id))
    c = r.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    return c


@router.patch("/{creator_id}", response_model=CreatorOut)
async def patch_creator(
    creator_id: int,
    body: CreatorPatch,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Creator).where(Creator.id == creator_id))
    c = r.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    data = body.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(c, k, v)
    await db.commit()
    await db.refresh(c)
    return c


@router.post("/{creator_id}/activate", response_model=CreatorOut)
async def activate_creator(
    creator_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Creator).where(Creator.id == creator_id))
    c = r.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    c.status = "active"
    await db.commit()
    await db.refresh(c)
    return c


@router.post("/{creator_id}/block", response_model=CreatorOut)
async def block_creator(
    creator_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Creator).where(Creator.id == creator_id))
    c = r.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    c.status = "blocked"
    await db.commit()
    await db.refresh(c)
    return c


@router.get("/{creator_id}/metrics")
async def creator_metrics(
    creator_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Creator).where(Creator.id == creator_id))
    c = r.scalar_one_or_none()
    if not c:
        raise HTTPException(status_code=404, detail="Not found")
    vid_n = await db.scalar(select(func.count(Video.id)).where(Video.creator_id == creator_id)) or 0
    pr_ids = (await db.execute(select(Product.id).where(Product.creator_id == creator_id))).scalars().all()
    clicks = orders = buyouts = 0
    for pid in pr_ids:
        cl, or_, bu = await product_wb_totals(db, int(pid))
        clicks += cl
        orders += or_
        buyouts += bu
    return {
        "creator_id": creator_id,
        "videos_count": int(vid_n),
        "clicks": clicks,
        "orders": orders,
        "buyouts": buyouts,
    }
