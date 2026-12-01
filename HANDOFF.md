# یادداشت تحویل — CRM فارسی، مرحله ۱

تاریخ: ۱۰ آذر ۱۴۰۵ (2026-12-01)
سند طراحی: https://claude.ai/artifact/3Q7nC2wLxEU5VRKyXdx3e5

## وضعیت

مرحله ۱ **اجرا و تست شده و سبز است** (۱۰ آذر ۱۴۰۵):

- Backend: ۳۲ تست pytest روی SQLite و PostgreSQL 16 سبز؛ `ruff check` (F، E9، B، I) تمیز؛ `makemigrations --check` بدون تغییر.
- Frontend: `npm run typecheck`، ۶ تست Vitest و `npm run build` سبز؛ `npm audit` بدون آسیب‌پذیری.
- End-to-End: ۴ تست Playwright روی Backend واقعی (PostgreSQL + Redis): ورود و پیام خطای فارسی، RTL و فونت Vazirmatn، ساخت کاربر و محدودیت دید دپارتمان، اعلان روی داشبورد، تاریخ شمسی، تم تاریک.
- `docker compose up` در محیط تست اجرا نشد چون دسترسی به Docker Hub نبود؛ روی سرور هدف با `deploy/install-ubuntu.sh` اجرا شود.

اصلاحات انجام‌شده هنگام اجرا:

- Exception Handler: پیام‌های پیش‌فرض DRF (که با fa-ir ترجمه می‌شوند) جایگزین پیام یکدست خودمان می‌شدند؛ اصلاح شد و تست ۴۰۱ دقیق‌تر شد.
- `XFrameOptionsMiddleware` اضافه شد (تنظیم `X_FRAME_OPTIONS` بدون آن اثری نداشت).
- ارتقای vitest به ۴ و jsdom به ۲۷ برای رفع آسیب‌پذیری‌های ابزار تست (فقط devDependencies).
- Modal برای دسترس‌پذیری `aria-labelledby` گرفت.
- `ruff.toml`، `playwright.config.ts`، `e2e/phase1.spec.ts` و `tsconfig.node.json` اضافه شدند.
- **Caddyfile اجرا نمی‌شد**: بلوک سراسری `email {$ACME_EMAIL}` با مقدار خالی خطای Parse می‌داد. حذف شد (با Caddy 2.10 برای localhost، IP و دامنه اعتبارسنجی شد).
- **خروج از سیستم گاهی کاربر را به داشبورد برمی‌گرداند**: `qc.clear()` کوئری me را از Observer جدا می‌کرد. با `resetSession` اصلاح شد.
- پیام محدودیت درخواست (۴۲۹) فارسی و با ارقام فارسی شد؛ سقف ورود برای هر IP با `LOGIN_RATE_PER_IP` قابل تنظیم است.
- اسکریپت نصب `deploy/install-ubuntu.sh` و فایل‌های `.dockerignore` اضافه شدند.
- اجرای کامل با تنظیمات prod پشت Caddy واقعی (HTTPS، Cookie امن) انجام شد و ۴ تست E2E از همان مسیر سبز شد.

## تصمیم‌های اعمال‌شده (پیش‌فرض‌های سند طراحی؛ کاربر هنوز به پرسش‌های باز پاسخ نداده)

- ماژول‌های مالی/انبار/تعمیرات/فروش در نسخه اول فقط دپارتمان‌اند.
- وضعیت تسک در سطح خود تسک است (برای مرحله ۲).
- احراز هویت با Session و Cookie (HttpOnly)، CSRF روی همه درخواست‌های تغییردهنده، حتی ورود.
- مجوز `department.view` سراسری برای کاربر عادی یعنی «دپارتمان‌های خودم».
- دپارتمان‌های پیش‌فرض فقط روی نصب خالی ساخته می‌شوند (`bootstrap`).
- اعلان حذف‌شده نرم حذف می‌شود (`is_deleted`).
- Celery و Channels هنوز اضافه نشده‌اند (مراحل ۳ و ۵).

## ساختار

- `backend/apps/accounts`: کاربر، نقش، مجوز (`rbac.py` منبع حقیقت، `access.py` بررسی مجوز)، ورود و خروج، سرویس‌ها.
- `backend/apps/departments`، `announcements`، `audit`، `reports` (داشبورد)، `core` (خطاها، صفحه‌بندی، Health).
- `frontend/src/app` (Router، Auth، تم، Layout)، `components/ui`، `features/*`، `lib` (api، تاریخ شمسی، ارقام).
- `deploy/` (docker-compose، Caddyfile، .env.example).
