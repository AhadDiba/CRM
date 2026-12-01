from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    """ثبت رویدادهای مهم. این جدول فقط درج می‌پذیرد و هرگز ویرایش یا حذف نمی‌شود."""

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    actor_username = models.CharField("نام کاربری انجام‌دهنده", max_length=64, blank=True)
    action = models.CharField("رویداد", max_length=64)
    target_type = models.CharField("نوع هدف", max_length=64, blank=True)
    target_id = models.CharField("شناسه هدف", max_length=64, blank=True)
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    user_agent = models.CharField("مرورگر", max_length=255, blank=True)
    metadata = models.JSONField("جزئیات", default=dict, blank=True)
    created_at = models.DateTimeField("زمان", auto_now_add=True)

    class Meta:
        db_table = "audit_logs"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["action", "created_at"], name="audit_action_created_idx"),
            models.Index(fields=["target_type", "target_id"], name="audit_target_idx"),
            models.Index(fields=["created_at"], name="audit_created_idx"),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise RuntimeError("رکورد Audit Log قابل ویرایش نیست.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise RuntimeError("رکورد Audit Log قابل حذف نیست.")
