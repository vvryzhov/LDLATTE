from celery import Celery
from celery.schedules import crontab

from app.config import get_settings

s = get_settings()
celery_app = Celery(
    "wb_analytics",
    broker=s.celery_broker_url,
    backend=s.celery_result_backend,
    include=["app.tasks.jobs"],
)

celery_app.conf.beat_schedule = {
    "sync-wb-nightly": {
        "task": "app.tasks.jobs.sync_wb_stats_daily",
        "schedule": crontab(hour=3, minute=0),
    },
    "export-sheets-morning": {
        "task": "app.tasks.jobs.export_google_sheets_daily",
        "schedule": crontab(hour=7, minute=0),
    },
    "cleanup-logs-weekly": {
        "task": "app.tasks.jobs.cleanup_old_logs",
        "schedule": crontab(hour=4, minute=30, day_of_week=1),
    },
}
celery_app.conf.timezone = "UTC"
