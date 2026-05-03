from typing import Annotated, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database import get_db
from app.services.settings_store import get_setting
from app.tasks.sheets_task import run_manual_export

router = APIRouter(prefix="/export", tags=["export"])


class ExportStatus(BaseModel):
    last_export_at: Optional[str] = None


@router.post("/google-sheets")
async def export_google_sheets(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    run_manual_export()
    return {"ok": True}


@router.get("/status", response_model=ExportStatus)
async def export_status(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[object, Depends(get_current_user)],
):
    at = await get_setting(db, "google_export_last_at")
    return ExportStatus(last_export_at=at)
