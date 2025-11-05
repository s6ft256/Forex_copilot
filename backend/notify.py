"""Notification helpers (Telegram integration)."""
from __future__ import annotations

import requests
from .config import settings


def send_telegram(text: str) -> dict:
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    if not token or not chat_id:
        return {"ok": False, "error": "telegram not configured"}
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    resp = requests.post(url, json={"chat_id": chat_id, "text": text})
    try:
        return resp.json()
    except Exception:
        return {"ok": False, "status_code": resp.status_code, "text": resp.text}
