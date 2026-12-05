# CRM سازمانی فارسی

سامانه مدیریت سازمان: Django + DRF در Backend، React + TypeScript + Vite + Tailwind در Frontend، PostgreSQL، Redis و Caddy، همه با Docker Compose.

سند طراحی کامل: https://claude.ai/artifact/3Q7nC2wLxEU5VRKyXdx3e5

**نصب یا آپدیت با یک دستور** (Ubuntu 22.04/24.04 یا Ubuntu داخل WSL ویندوز):

```bash
curl -fsSL https://raw.githubusercontent.com/AhadDiba/CRM/main/install.sh | sudo bash
```

راهنمای کامل نصب Ubuntu و Windows: [INSTALL.md](INSTALL.md)

## وضعیت

| مرحله | محتوا | وضعیت |
| --- | --- | --- |
| ۱ | ساختار، احراز هویت، کاربران، دپارتمان‌ها، مجوزها، داشبورد، اعلانات، Audit Log | ✅ تست‌شده |
| ۲ | تسک، گزارش کار، تأیید/برگشت، پیوست، آپدیت محلی | ✅ تست‌شده (۵۸ pytest، ۱۰ Vitest، ۵ Playwright، تست آپدیت و برگشت) |
| ۳ | چت، اعلان لحظه‌ای، WebSocket | — |
| ۴ | گزارش‌گیری، نمودار، Excel/CSV | — |
| ۵ | بکاپ، ریستور، آپدیت، Rollback | — |
| ۶ | نصب Windows/Ubuntu، دامنه، TLS، PWA | — |

## نصب روی سرور Ubuntu (22.04 یا 24.04)

```bash
# روی کامپیوتر خودتان: کپی بسته روی سرور
scp crm.zip root@SERVER_IP:/opt/
# روی سرور
ssh root@SERVER_IP
cd /opt && apt-get install -y unzip && unzip -o crm.zip && cd crm
sudo bash deploy/install-ubuntu.sh            # یا: sudo bash deploy/install-ubuntu.sh crm.example.com
```

اسکریپت Docker را از مخزن رسمی Ubuntu نصب می‌کند، `deploy/.env` را با Secretهای تصادفی می‌سازد، سرویس‌ها را بالا می‌آورد، سلامت را بررسی می‌کند و نام کاربری و رمز اولیه مدیر را چاپ می‌کند.
اگر سرور به Docker Hub دسترسی ندارد: `sudo DOCKER_MIRROR=https://docker.arvancloud.ir bash deploy/install-ubuntu.sh`

اجرای دوباره اسکریپت یا `docker compose up -d` هیچ داده‌ای را پاک نمی‌کند: migrate و bootstrap هر دو Idempotent هستند و `.env` موجود دست نمی‌خورد.

## آپدیت (بدون GitHub، فقط با یک فایل)

```bash
scp crm.zip root@SERVER_IP:/opt/                          # روی کامپیوتر خودتان
sudo bash /opt/crm/deploy/update.sh /opt/crm.zip          # روی سرور
```

1. بسته بررسی می‌شود (zip سالم، ساختار درست، نسخه جدیدتر از نسخه فعلی).
2. بکاپ کامل گرفته می‌شود (دیتابیس، فایل‌های پیوست، کد و تنظیمات) در `/opt/crm-backups`. ۱۰ بکاپ آخر نگه داشته می‌شود.
3. نسخه جدید ساخته می‌شود، در حالی که نسخه فعلی هنوز کار می‌کند. اگر ساخت خطا بدهد، هیچ تغییری روی سیستم انجام نمی‌شود.
4. نسخه جدید جایگزین می‌شود و Migrationها اجرا می‌شوند. `deploy/.env` (رمزها و دامنه) دست نمی‌خورد.
5. سلامت سیستم بررسی می‌شود. اگر سیستم سالم بالا نیاید، **کد و دیتابیس خودکار به حالت قبل برمی‌گردند**.

| کار | دستور |
| --- | --- |
| بکاپ دستی | `sudo bash /opt/crm/deploy/backup.sh` |
| فهرست بکاپ‌ها | `sudo bash /opt/crm/deploy/rollback.sh` |
| برگشت به یک بکاپ | `sudo bash /opt/crm/deploy/rollback.sh /opt/crm-backups/<پوشه>` |
| نسخه فعلی | `cat /opt/crm/VERSION` یا `/api/v1/health` |

آپدیت به اینترنت سرور نیاز دارد (Docker Hub، pip، npm). آپدیت کاملاً آفلاین با Imageهای از پیش ساخته‌شده در مرحله ۵ اضافه می‌شود.

## توسعه

```bash
# Backend
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements/dev.txt
pytest

# Frontend
cd frontend
npm install
npm run dev        # http://localhost:5173 ، درخواست‌های /api به localhost:8000 می‌روند
npm test
npm run typecheck
npm run build

# تست End-to-End (Backend روی 8000 و `npm run dev` در حال اجرا، پس از `manage.py bootstrap`)
npx playwright install chromium   # یک‌بار؛ یا E2E_CHROME=/usr/bin/google-chrome
E2E_ADMIN_PASSWORD='...' npm run e2e
```

Lint Backend: `ruff check .` (قواعد در `backend/ruff.toml`).

## اصول

- تمام رابط کاربری فارسی و RTL؛ تاریخ در UI شمسی و در دیتابیس UTC.
- همه مجوزها در Backend بررسی می‌شوند (`apps/accounts/access.py`)؛ Frontend فقط نمایش را تنظیم می‌کند.
- Secretها فقط در `deploy/.env` (خارج از Git).
- رویدادهای مهم در `audit_logs` ثبت می‌شوند و این جدول قابل ویرایش یا حذف نیست؛ رمز و توکن هرگز در آن یا در لاگ ذخیره نمی‌شود.
