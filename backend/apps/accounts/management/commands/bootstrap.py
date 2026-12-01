"""آماده‌سازی Idempotent سیستم پس از migrate: نقش‌ها، مجوزها و Super Admin اولیه.

اجرای مجدد هیچ داده‌ای را تغییر نمی‌دهد یا حذف نمی‌کند.
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.services import ensure_initial_super_admin, sync_rbac
from apps.core.errors import DomainError
from apps.departments.services import seed_default_departments


class Command(BaseCommand):
    help = "همگام‌سازی نقش‌ها و ساخت مدیر کل اولیه در صورت نبود"

    def handle(self, *args, **options):
        sync_rbac()
        self.stdout.write("نقش‌ها و مجوزها همگام شدند.")
        created = seed_default_departments()
        if created:
            self.stdout.write(f"{created} دپارتمان پیش‌فرض ساخته شد.")
        username = settings.INITIAL_ADMIN_USERNAME
        password = settings.INITIAL_ADMIN_PASSWORD
        try:
            user = ensure_initial_super_admin(username, password)
        except DomainError as exc:
            raise CommandError(exc.message) from exc
        if user:
            self.stdout.write(self.style.SUCCESS(f"مدیر کل «{user.username}» ساخته شد."))
        else:
            self.stdout.write("مدیر کل از قبل وجود دارد؛ تغییری داده نشد.")
