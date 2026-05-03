from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product


async def find_or_create_product(
    db: AsyncSession,
    creator_id: int,
    wb_article: str,
    title: str | None = None,
) -> Product:
    r = await db.execute(
        select(Product).where(Product.creator_id == creator_id, Product.wb_article == wb_article)
    )
    p = r.scalar_one_or_none()
    if p:
        return p
    t = title or f"Товар {wb_article}"
    p = Product(creator_id=creator_id, wb_article=wb_article, title=t, is_active=True)
    db.add(p)
    await db.flush()
    return p
