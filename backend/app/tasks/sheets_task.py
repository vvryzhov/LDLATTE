from datetime import datetime, timezone

from app.database import SessionLocal
from app.services.google_sheets_export import export_to_sheets_stub
from app.services.settings_store_sync import set_setting


def run_manual_export() -> bool:
    db = SessionLocal()
    try:
        ok = export_to_sheets_stub("", [])
        set_setting(db, "google_export_last_at", datetime.now(timezone.utc).isoformat())
        return ok
    finally:
        db.close()
