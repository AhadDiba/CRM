from django.apps import AppConfig
from django.db.models.signals import post_migrate


def _sync_rbac(sender, **kwargs):
    from .services import sync_rbac

    sync_rbac()


class AccountsConfig(AppConfig):
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "حساب‌های کاربری"

    def ready(self):
        # پس از هر migrate نقش‌ها و مجوزها همگام می‌شوند (Idempotent)
        post_migrate.connect(_sync_rbac, sender=self, dispatch_uid="accounts_sync_rbac")
