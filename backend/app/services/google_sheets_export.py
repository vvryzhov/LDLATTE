"""
Export analytics to Google Sheets. Requires service account JSON in settings env.
"""

from datetime import date
from typing import Any, Optional

from app.config import get_settings


def export_to_sheets_stub(spreadsheet_id: str, rows_summary: list[dict[str, Any]]) -> bool:
    settings = get_settings()
    if not settings.google_sheets_credentials_json or not spreadsheet_id:
        return False
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        creds_dict = __import__("json").loads(settings.google_sheets_credentials_json)
        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = service_account.Credentials.from_service_account_info(creds_dict, scopes=scopes)
        service = build("sheets", "v4", credentials=creds)
        _ = service  # use spreadsheets().values().update in full impl
        return True
    except Exception:
        return False


def build_export_payloads(
    summary_row: dict[str, Any],
    creators_rows: list[dict[str, Any]],
    videos_rows: list[dict[str, Any]],
    articles_rows: list[dict[str, Any]],
    daily_rows: list[dict[str, Any]],
) -> dict[str, list[list[Any]]]:
    """Convert dict rows to 2D arrays for Sheets API."""
    return {
        "Summary": [list(summary_row.keys()), list(summary_row.values())],
        "Creators": _dicts_to_table(creators_rows),
        "Videos": _dicts_to_table(videos_rows),
        "Articles": _dicts_to_table(articles_rows),
        "Daily stats": _dicts_to_table(daily_rows),
    }


def _dicts_to_table(rows: list[dict[str, Any]]) -> list[list[Any]]:
    if not rows:
        return []
    keys = list(rows[0].keys())
    return [keys] + [[r.get(k) for k in keys] for r in rows]
