from django.db import transaction

from apps.audit.services import Actions, log_action
from apps.core.errors import DomainError

from .models import Announcement


def _validate_window(publish_at, expire_at) -> None:
    if expire_at is not None and publish_at is not None and expire_at <= publish_at:
        raise DomainError(
            "زمان انقضا باید بعد از زمان انتشار باشد.", fields={"expire_at": ["زمان انقضا باید بعد از زمان انتشار باشد."]}
        )


@transaction.atomic
def create_announcement(*, actor, request, **data) -> Announcement:
    _validate_window(data.get("publish_at"), data.get("expire_at"))
    data = {k: v for k, v in data.items() if v is not None or k == "expire_at"}
    ann = Announcement.objects.create(author=actor, **data)
    log_action(Actions.ANNOUNCEMENT_CREATED, actor=actor, target=ann, request=request, title=ann.title)
    # اعلان لحظه‌ای به کاربران در مرحله ۳ (سیستم اعلان داخلی) اضافه می‌شود
    return ann


@transaction.atomic
def update_announcement(*, actor, request, announcement: Announcement, data: dict) -> Announcement:
    ann = Announcement.objects.select_for_update().get(pk=announcement.pk)
    _validate_window(data.get("publish_at", ann.publish_at), data.get("expire_at", ann.expire_at))
    changed = []
    for field in ("title", "body", "is_pinned", "publish_at", "expire_at"):
        if field in data and data[field] != getattr(ann, field):
            setattr(ann, field, data[field])
            changed.append(field)
    if changed:
        ann.save()
        log_action(Actions.ANNOUNCEMENT_UPDATED, actor=actor, target=ann, request=request, fields=changed)
    return ann


@transaction.atomic
def delete_announcement(*, actor, request, announcement: Announcement) -> None:
    announcement.is_deleted = True
    announcement.save(update_fields=["is_deleted", "updated_at"])
    log_action(Actions.ANNOUNCEMENT_DELETED, actor=actor, target=announcement, request=request, title=announcement.title)
