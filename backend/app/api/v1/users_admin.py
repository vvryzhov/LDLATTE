from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_admin
from app.core.security import hash_password
from app.database import get_db
from app.models import User
from app.schemas.user_admin import UserCreateAdmin, UserOutAdmin

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOutAdmin])
async def list_users(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(require_admin)],
):
    r = await db.execute(select(User))
    return list(r.scalars().all())


@router.post("", response_model=UserOutAdmin)
async def create_user(
    body: UserCreateAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(require_admin)],
):
    exists = await db.scalar(select(User.id).where(User.email == body.email))
    if exists:
        raise HTTPException(status_code=400, detail="Email exists")
    u = User(email=body.email, password_hash=hash_password(body.password), role=body.role)
    db.add(u)
    await db.commit()
    await db.refresh(u)
    return u
