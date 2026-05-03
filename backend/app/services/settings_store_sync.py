from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Setting


def get_setting(db: Session, key: str) -> Optional[str]:
    r = db.execute(select(Setting).where(Setting.key == key))
    s = r.scalar_one_or_none()
    return s.value if s else None


def set_setting(db: Session, key: str, value: str, is_secret: bool = False) -> None:
    r = db.execute(select(Setting).where(Setting.key == key))
    s = r.scalar_one_or_none()
    if s:
        s.value = value
        s.is_secret = is_secret
    else:
        db.add(Setting(key=key, value=value, is_secret=is_secret))
    db.commit()
