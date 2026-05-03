"""
Wildberries Seller API — каркас. Подставьте реальные endpoint'ы из документации WB.
"""

from datetime import date
from typing import Any

import httpx

from app.config import get_settings


def fetch_nm_daily_stats_sync(api_token: str, nm_id: str, stat_date: date) -> dict[str, Any]:
    _ = get_settings()
    _ = stat_date
    url = "https://statistics-api.wildberries.ru/api/v1/supplier/stocks"
    headers = {"Authorization": api_token}
    try:
        with httpx.Client(timeout=30.0) as client:
            r = client.get(url, headers=headers)
            if r.status_code != 200:
                return {
                    "clicks": None,
                    "orders": None,
                    "buyouts": None,
                    "data_status": "not_available",
                    "raw_payload": {"http_status": r.status_code},
                }
            return {
                "clicks": 0,
                "orders": 0,
                "buyouts": 0,
                "data_status": "ok",
                "raw_payload": {"note": "stub_parse"},
            }
    except Exception as exc:
        return {
            "clicks": None,
            "orders": None,
            "buyouts": None,
            "data_status": "not_available",
            "raw_payload": {"error": str(exc)},
        }
