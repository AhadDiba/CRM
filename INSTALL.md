# راهنمای نصب CRM سازمانی — Ubuntu و Windows

نسخه 0.2.1 · نسخه آنلاین و قابل ویرایش این راهنما: https://claude.ai/artifact/SWECRwmRRfaXtQvd8zvTYK

## پیش از شروع

برای سرور اصلی سازمان، **Ubuntu** پایدارترین و تست‌شده‌ترین مسیر است. نصب روی ویندوز هم ممکن است، ولی هنوز روی ویندوز واقعی تست نشده است.

| سیستم | روش | مناسب برای | وضعیت تست |
| --- | --- | --- | --- |
| Ubuntu 22.04 یا 24.04 | مستقیم، با یک اسکریپت | سرور اصلی سازمان | اسکریپت‌ها تست شده‌اند؛ Docker واقعی هنوز نه |
| Windows 10 یا 11 | WSL2 + Docker Desktop | یک کامپیوتر همیشه‌روشن در دفتر | تست نشده |
| Windows Server | ماشین مجازی Ubuntu روی Hyper-V | سازمان‌هایی که فقط ویندوز سرور دارند | همان مسیر Ubuntu |

**حداقل سخت‌افزار:** ۲ هسته، ۴ گیگ رم (۸ گیگ پیشنهادی)، ۲۰ گیگ فضای خالی. برای ۵۰۰ کاربر: ۴ هسته و ۸ گیگ.

**لازم دارید:** فایل `crm.zip`، دسترسی مدیر (root یا Administrator)، اینترنت روی سرور فقط برای نصب و آپدیت، و اختیاری یک دامنه (مثلاً `crm.company.ir`) برای گواهی HTTPS معتبر. بدون دامنه با IP کار می‌کند ولی مرورگر هشدار امنیتی نشان می‌دهد.

## نصب سریع با یک دستور (از GitHub)

روی Ubuntu 22.04/24.04 (یا Ubuntu داخل WSL ویندوز) با کاربر root یا sudo:

```bash
curl -fsSL https://raw.githubusercontent.com/AhadDiba/CRM/main/install.sh | sudo bash
```

با دامنه یا IP مشخص: `... | sudo bash -s -- crm.company.ir`. سرور داخل ایران با میرور Docker: `... | sudo DOCKER_MIRROR=https://docker.arvancloud.ir bash`.

اسکریپت آخرین نسخه را از GitHub دانلود می‌کند، در `/opt/crm` قرار می‌دهد و همان نصب بخش بعد را اجرا می‌کند. **اجرای دوباره همین دستور روی سیستمی که نصب است، آن را آپدیت می‌کند** (با بکاپ و برگشت خودکار). برای این روش مخزن GitHub باید Public باشد؛ در غیر این صورت از روش فایل zip در بخش بعد استفاده کنید.

## نصب روی Ubuntu (با فایل zip، بدون GitHub)

کل نصب با یک اسکریپت انجام می‌شود (۵ تا ۱۰ دقیقه): Docker را نصب می‌کند، رمزها را تصادفی می‌سازد، سیستم را بالا می‌آورد و آدرس و رمز مدیر را نشان می‌دهد.

1. **سرور را آماده کنید.** Ubuntu 22.04 یا 24.04 تازه. پورت‌های **80** و **443** را در پنل شرکت سرور باز کنید. اگر دامنه دارید، یک رکورد A به IP سرور بسازید.
2. **فایل را به سرور بفرستید** (مک: Terminal؛ ویندوز: PowerShell یا برنامه WinSCP):
   ```bash
   scp ~/Desktop/CRM/crm.zip root@SERVER_IP:/opt/
   ```
3. **وارد سرور شوید:** `ssh root@SERVER_IP`
4. **فایل را باز کنید و نصب را اجرا کنید:**
   ```bash
   cd /opt && apt-get install -y unzip && unzip -o crm.zip && cd crm
   bash deploy/install-ubuntu.sh            # یا با دامنه: bash deploy/install-ubuntu.sh crm.company.ir
   ```
5. **رمز مدیر را یادداشت کنید.** در پایان، آدرس، نام کاربری (`admin`) و رمز اولیه نمایش داده می‌شود. بعداً هم در `/opt/crm/deploy/.env` (خط `CRM_ADMIN_PASSWORD`) هست.

اگر دانلود از Docker Hub خطا داد (سرور در ایران):

```bash
DOCKER_MIRROR=https://docker.arvancloud.ir bash deploy/install-ubuntu.sh
```

اجرای دوباره اسکریپت امن است: داده‌ها و رمزهای قبلی دست نمی‌خورند.

## نصب روی Windows 10 یا 11

برنامه داخل یک Ubuntu کوچک (WSL2) با Docker Desktop اجرا می‌شود و همان اسکریپت Ubuntu به کار می‌رود.

1. **مجازی‌سازی:** Task Manager ← Performance ← CPU ← Virtualization باید Enabled باشد (وگرنه از BIOS فعالش کنید).
2. **WSL و Ubuntu:** روی Start راست‌کلیک ← Terminal (Admin):
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
   ری‌استارت کنید، Ubuntu را از منوی Start باز کنید و نام کاربری و رمز بسازید.
3. **Docker Desktop** را نصب کنید (گزینه «Use WSL 2» تیک بخورد). در تنظیمات آن:
   - Resources ← WSL integration: Ubuntu-24.04 روشن.
   - General: «Start Docker Desktop when you sign in» تیک.
   - اگر Docker Hub خطا داد: Docker Engine، داخل آکولاد اضافه کنید `"registry-mirrors": ["https://docker.arvancloud.ir"]` و Apply & restart.
4. **آی‌پی کامپیوتر:** در PowerShell `ipconfig` ← IPv4 Address (مثلاً `192.168.1.50`).
5. **نصب** در پنجره Ubuntu (نام کاربری و آی‌پی را عوض کنید):
   ```bash
   sudo mkdir -p /opt && sudo cp /mnt/c/Users/Ali/Downloads/crm.zip /opt/
   cd /opt && sudo apt-get install -y unzip && sudo unzip -o crm.zip && cd crm
   sudo bash deploy/install-ubuntu.sh 192.168.1.50
   ```
6. **فایروال:** اگر ویندوز پرسید، «Private networks» را مجاز کنید. آدرس: `https://192.168.1.50`
7. **همیشه روشن:** Settings ← System ← Power ← Sleep: Never. بعد از ری‌استارت باید وارد ویندوز شوید تا Docker Desktop و برنامه بالا بیایند.

استفاده رایگان از Docker Desktop فقط برای سازمان‌های زیر ۲۵۰ نفر و درآمد سالانه کمتر از ۱۰ میلیون دلار مجاز است.

## نصب روی Windows Server

یک ماشین مجازی Ubuntu می‌سازیم و نصب را مثل بخش Ubuntu انجام می‌دهیم.

1. Server Manager ← Add Roles and Features ← **Hyper-V**، سپس ری‌استارت.
2. Hyper-V Manager ← Virtual Switch Manager ← **External** (وصل به کارت شبکه اصلی).
3. ماشین مجازی جدید با ISO اوبونتو Server 24.04: Generation 2، ۸ گیگ رم، ۴ پردازنده، دیسک ۶۰ گیگ، سوییچ External. در Security، Secure Boot template = «Microsoft UEFI Certificate Authority».
4. هنگام نصب Ubuntu گزینه «Install OpenSSH server» را تیک بزنید و یک IP ثابت بدهید (مثلاً `192.168.1.60`).
5. Settings ماشین ← Automatic Start Action ← **Always start**.
6. ادامه از مرحله ۲ بخش Ubuntu، با آی‌پی ماشین مجازی.

## بعد از نصب

1. آدرس را باز کنید. با IP، مرورگر هشدار می‌دهد: Advanced ← Proceed.
2. رمز مدیر را عوض کنید: منوی بالای صفحه ← «پروفایل و رمز عبور».
3. مدیریت ← دپارتمان‌ها: مالی، انبار، تعمیرات و فروش از قبل ساخته شده‌اند.
4. مدیریت ← کاربران ← کاربر جدید، و دپارتمان‌های هر کاربر را تیک بزنید.
5. آدرس را به همکاران بدهید.

**IP سرور را ثابت کنید** (DHCP Reservation در مودم یا روتر). اگر آدرس عوض شد، در `/opt/crm/deploy/.env` سه خط `CRM_DOMAIN`، `DJANGO_ALLOWED_HOSTS` و `DJANGO_CSRF_TRUSTED_ORIGINS` را اصلاح کنید و اجرا کنید:

```bash
cd /opt/crm/deploy && sudo docker compose up -d
```

## آپدیت، بکاپ و برگشت

**از GitHub:** همان دستور نصب سریع را دوباره اجرا کنید. **با فایل zip:** فایل `crm.zip` جدید را در `/opt/` بگذارید و اجرا کنید. قبل از هر تغییری بکاپ کامل گرفته می‌شود و اگر نسخه جدید سالم بالا نیاید، سیستم خودکار به نسخه و دیتابیس قبلی برمی‌گردد.

| کار | دستور |
| --- | --- |
| آپدیت از GitHub | `curl -fsSL https://raw.githubusercontent.com/AhadDiba/CRM/main/install.sh \| sudo bash` |
| آپدیت با فایل zip | `sudo bash /opt/crm/deploy/update.sh /opt/crm.zip` |
| بکاپ دستی | `sudo bash /opt/crm/deploy/backup.sh` |
| فهرست بکاپ‌ها | `sudo bash /opt/crm/deploy/rollback.sh` |
| برگشت به یک بکاپ | `sudo bash /opt/crm/deploy/rollback.sh /opt/crm-backups/<نام پوشه>` |
| نسخه فعلی | `cat /opt/crm/VERSION` |
| ری‌استارت | `cd /opt/crm/deploy && sudo docker compose restart` |

بکاپ‌ها در `/opt/crm-backups` روی همان سرور هستند (۱۰ تای آخر). هر هفته آن‌ها را به جای دیگری کپی کنید:

```bash
scp -r root@SERVER_IP:/opt/crm-backups ~/Desktop/CRM/
```

## عیب‌یابی

اگر مشکل در جدول نیست، آخرین ۳۰ خط خروجی اسکریپت یا خروجی این دستور را بفرستید:

```bash
cd /opt/crm/deploy && sudo docker compose ps && sudo docker compose logs --tail=100 backend
```

| مشکل | راه‌حل |
| --- | --- |
| دریافت Image از Docker Hub ممکن نشد / خطای 403 | `sudo DOCKER_MIRROR=https://docker.arvancloud.ir bash deploy/install-ubuntu.sh` (ویندوز: میرور در تنظیمات Docker Desktop) |
| `port is already allocated` یا پورت 80/443 اشغال | برنامه دیگر (IIS، Apache، Nginx) را متوقف کنید، یا در `deploy/.env` بنویسید `HTTP_PORT=8080` و `HTTPS_PORT=8443` و `DJANGO_CSRF_TRUSTED_ORIGINS=https://آی‌پی:8443`، سپس `sudo docker compose up -d`. آدرس: `https://آی‌پی:8443` |
| شکست در `pip install` یا `npm ci` | سرور به PyPI یا npm دسترسی ندارد؛ اینترنت را بررسی کنید و خروجی را بفرستید. |
| سرویس پس از ۵ دقیقه آماده نشد | خروجی لاگی را که اسکریپت چاپ می‌کند بفرستید. |
| موقع ورود: «نشست امنیتی منقضی شده است» | دقیقاً با همان آدرسی وارد شوید که هنگام نصب دادید (بخش «بعد از نصب»). |
| رمز مدیر فراموش شده | `cd /opt/crm/deploy && sudo docker compose exec backend python manage.py changepassword admin` |
| ویندوز: `docker: command not found` در Ubuntu | Docker Desktop ← Resources ← WSL integration ← Ubuntu روشن؛ پنجره Ubuntu را دوباره باز کنید. |
| ویندوز: کامپیوترهای دیگر وصل نمی‌شوند | در Windows Defender Firewall پورت 443 را برای شبکه Private باز کنید؛ نوع شبکه ویندوز Private باشد. |
