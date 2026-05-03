from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_admin
from app.database import get_db
from app.services.settings_store import get_setting, set_setting
from app.tasks.jobs import sync_wb_stats_daily

router = APIRouter(prefix="/integrations/wb", tags=["wb"])


class WbTokenBody(BaseModel):
    api_token: str


class WbStatusOut(BaseModel):
    last_sync_at: Optional[str] = None
    last_sync_ok: Optional[str] = None
    token_configured: bool


@router.post("/check")
async def wb_check(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(require_admin)],
    body: WbTokenBody,
):
    token = body.api_token.strip()
    if not token:
        raise HTTPException(status_code=400, detail="Empty token")
    await set_setting(db, "wb_api_token", token, is_secret=True)
    return {"ok": True, "message": "Token saved; use Sync for full validation."}


@router.post("/sync")
async def wb_sync_trigger(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    sync_wb_stats_daily.delay()
    await set_setting(db, "wb_sync_requested_at", datetime.now(timezone.utc).isoformat())
    return {"ok": True, "queued": True}


@router.get("/status", response_model=WbStatusOut)
async def wb_status(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    t = await get_setting(db, "wb_api_token")
    last = await get_setting(db, "wb_last_sync_at")
    ok = await get_setting(db, "wb_last_sync_ok")
    return WbStatusOut(last_sync_at=last, last_sync_ok=ok, token_configured=bool(t))
