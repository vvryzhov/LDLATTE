from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.models import Product
from app.schemas.product import ProductCreate, ProductOut, ProductPatch

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
async def list_products(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
    creator_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 200,
):
    q = select(Product).offset(skip).limit(limit).order_by(Product.id.desc())
    if creator_id:
        q = q.where(Product.creator_id == creator_id)
    r = await db.execute(q)
    return list(r.scalars().all())


@router.post("", response_model=ProductOut)
async def create_product(
    body: ProductCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    p = Product(
        wb_article=body.wb_article,
        title=body.title,
        creator_id=body.creator_id,
        is_active=body.is_active,
        comment=body.comment,
    )
    db.add(p)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Duplicate or invalid product")
    await db.refresh(p)
    return p


@router.patch("/{product_id}", response_model=ProductOut)
async def patch_product(
    product_id: int,
    body: ProductPatch,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    r = await db.execute(select(Product).where(Product.id == product_id))
    p = r.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    await db.commit()
    await db.refresh(p)
    return p
