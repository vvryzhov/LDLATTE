from urllib.parse import urlparse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Platform


def detect_platform_code(url: str) -> str | None:
    u = url.lower().strip()
    host = urlparse(u).netloc.lower()
    if "instagram.com" in host or "instagr.am" in host:
        return "instagram"
    if "tiktok.com" in host or "vm.tiktok.com" in host:
        return "tiktok"
    if "vk.com" in host or "vk.ru" in host:
        return "vk"
    if "youtube.com" in host or "youtu.be" in host:
        return "youtube_shorts"
    return None


async def get_platform_id_by_code(db: AsyncSession, code: str) -> int | None:
    r = await db.execute(select(Platform.id).where(Platform.code == code))
    row = r.first()
    return int(row[0]) if row else None
