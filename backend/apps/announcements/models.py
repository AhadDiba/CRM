from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.core.models import TimeStampedModel


class AnnouncementQuerySet(models.QuerySet):
    def active(self, now=None):
        """اعلان‌های منتشرشده و منقضی‌نشده؛ منقضی‌ها خودکار از این فهرست خارج می‌شوند."""
        now = now or timezone.now()
        return self.filter(is_deleted=False, publish_at__lte=now).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gt=now)
        )


class Announcement(TimeStampedModel):
    title = models.CharField("عنوان", max_length=200)
    body = models.TextField("متن")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="announcements")
    is_pinned = models.BooleanField("سنجاق‌شده", default=False)
    publish_at = models.DateTimeField("زمان انتشار", default=timezone.now)
    expire_at = models.DateTimeField("زمان انقضا", null=True, blank=True)
    is_deleted = models.BooleanField("حذف‌شده", default=False)

    objects = AnnouncementQuerySet.as_manager()

    class Meta:
        db_table = "announcements"
        ordering = ["-is_pinned", "-publish_at", "-id"]
        indexes = [models.Index(fields=["publish_at", "expire_at"], name="announcement_window_idx")]
        constraints = [
            models.CheckConstraint(
                condition=Q(expire_at__isnull=True) | Q(expire_at__gt=models.F("publish_at")),
                name="announcement_expire_after_publish",
            )
        ]

    def __str__(self) -> str:
        return self.title
