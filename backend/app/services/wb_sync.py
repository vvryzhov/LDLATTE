from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product, WbStatsDaily
from app.services.settings_store_sync import get_setting, set_setting
from app.services.wb_client import fetch_nm_daily_stats_sync


def run_daily_wb_sync(db: Session) -> None:
    token = get_setting(db, "wb_api_token")
    now = datetime.now(timezone.utc).date()
    if not token:
        set_setting(
            db,
            "wb_last_sync_message",
            "no_token",
        )
        return
    products = db.execute(select(Product).where(Product.is_active.is_(True))).scalars().all()
    for p in products:
        data = fetch_nm_daily_stats_sync(token, p.wb_article, now)
        existing = db.execute(
            select(WbStatsDaily).where(WbStatsDaily.product_id == p.id, WbStatsDaily.stat_date == now)
        ).scalar_one_or_none()
        clicks = data.get("clicks")
        orders = data.get("orders")
        buyouts = data.get("buyouts")
        status = data.get("data_status", "ok")
        raw = data.get("raw_payload")
        if existing:
            existing.clicks = clicks
            existing.orders = orders
            existing.buyouts = buyouts
            existing.data_status = status
            existing.raw_payload = raw
        else:
            db.add(
                WbStatsDaily(
                    product_id=p.id,
                    stat_date=now,
                    clicks=clicks,
                    orders=orders,
                    buyouts=buyouts,
                    data_status=status,
                    raw_payload=raw,
                )
            )
    db.commit()
    set_setting(db, "wb_last_sync_at", datetime.now(timezone.utc).isoformat())
    set_setting(db, "wb_last_sync_ok", "true")
