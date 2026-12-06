"""ارسال رویداد لحظه‌ای به کاربران. اگر Redis در دسترس نباشد، فقط لاگ می‌شود و درخواست اصلی خراب نمی‌شود
(رابط کاربری در این حالت با پرس‌وجوی دوره‌ای به‌روز می‌ماند)."""

import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction

logger = logging.getLogger(__name__)


def user_group(user_id: int) -> str:
    return f"user.{user_id}"


def notify_users(user_ids, payload: dict) -> None:
    ids = sorted(set(user_ids))

    def send():
        layer = get_channel_layer()
        if layer is None:
            return
        for uid in ids:
            try:
                async_to_sync(layer.group_send)(user_group(uid), {"type": "push", "payload": payload})
            except Exception:  # noqa: BLE001 — ارسال لحظه‌ای نباید عملیات اصلی را خراب کند
                logger.warning("realtime push failed", exc_info=True)
                return

    transaction.on_commit(send)
