from datetime import datetime, timedelta, timezone

from celery import shared_task
from sqlalchemy import delete

from app.database import SessionLocal
from app.models import AuditLog


@shared_task(name="app.tasks.jobs.sync_wb_stats_daily")
def sync_wb_stats_daily():
    from app.services.wb_sync import run_daily_wb_sync

    db = SessionLocal()
    try:
        run_daily_wb_sync(db)
    finally:
        db.close()


@shared_task(name="app.tasks.jobs.export_google_sheets_daily")
def export_google_sheets_daily():
    from app.tasks.sheets_task import run_manual_export

    run_manual_export()


@shared_task(name="app.tasks.jobs.notify_creator_video_approved")
def notify_creator_video_approved(telegram_id: int, video_id: int):
    _send_telegram_stub(telegram_id, f"Ролик #{video_id} одобрен.")


@shared_task(name="app.tasks.jobs.notify_creator_video_rejected")
def notify_creator_video_rejected(telegram_id: int, video_id: int, reason: str):
    _send_telegram_stub(telegram_id, f"Ролик #{video_id} отклонён. Причина: {reason}")


@shared_task(name="app.tasks.jobs.notify_creator_generic")
def notify_creator_generic(telegram_id: int, text: str):
    _send_telegram_stub(telegram_id, text)


def _send_telegram_stub(telegram_id: int, text: str) -> None:
    import logging

    logging.getLogger(__name__).info("TG notify %s: %s", telegram_id, text[:200])


@shared_task(name="app.tasks.jobs.cleanup_old_logs")
def cleanup_old_logs():
    db = SessionLocal()
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(days=90)
        db.execute(delete(AuditLog).where(AuditLog.created_at < cutoff))
        db.commit()
    finally:
        db.close()
