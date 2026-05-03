from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Setting


async def get_setting(db: AsyncSession, key: str) -> Optional[str]:
    r = await db.execute(select(Setting).where(Setting.key == key))
    s = r.scalar_one_or_none()
    return s.value if s else None


async def set_setting(db: AsyncSession, key: str, value: str, is_secret: bool = False) -> None:
    r = await db.execute(select(Setting).where(Setting.key == key))
    s = r.scalar_one_or_none()
    if s:
        s.value = value
        s.is_secret = is_secret
    else:
        db.add(Setting(key=key, value=value, is_secret=is_secret))
    await db.commit()
