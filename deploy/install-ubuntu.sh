#!/usr/bin/env bash
# نصب و اجرای CRM روی Ubuntu 22.04/24.04. اجرای دوباره امن است و هیچ داده‌ای را پاک نمی‌کند.
#
# استفاده:   sudo bash deploy/install-ubuntu.sh [دامنه یا IP]
# متغیر اختیاری: DOCKER_MIRROR=https://docker.arvancloud.ir  (اگر Docker Hub از سرور در دسترس نیست)
set -euo pipefail

DEPLOY_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DEPLOY_DIR"

say() { printf '\n==> %s\n' "$*"; }
fail() { printf '\n[خطا] %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || fail "اسکریپت را با sudo اجرا کنید."
. /etc/os-release
[ "${ID:-}" = "ubuntu" ] || fail "این اسکریپت فقط برای Ubuntu است (سیستم فعلی: ${PRETTY_NAME:-نامشخص})."

DOMAIN="${1:-}"
if [ -z "$DOMAIN" ]; then
  DOMAIN="$(curl -fsS --max-time 5 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')"
fi
[ -n "$DOMAIN" ] || fail "دامنه یا IP سرور مشخص نشد. آن را به‌عنوان آرگومان بدهید."

say "۱/۵ نصب Docker (از مخزن رسمی Ubuntu)"
if ! command -v docker >/dev/null 2>&1; then
  apt-get update -y
  apt-get install -y docker.io curl openssl ca-certificates
  apt-get install -y docker-compose-v2 || apt-get install -y docker-compose-plugin || true
fi
if [ -n "${DOCKER_MIRROR:-}" ]; then
  mkdir -p /etc/docker
  printf '{\n  "registry-mirrors": ["%s"]\n}\n' "$DOCKER_MIRROR" > /etc/docker/daemon.json
fi
systemctl enable --now docker >/dev/null 2>&1 || true
[ -n "${DOCKER_MIRROR:-}" ] && systemctl restart docker
docker compose version >/dev/null 2>&1 || fail "docker compose نصب نشد. خروجی بالا را بفرستید."

say "۲/۵ ساخت فایل تنظیمات .env"
ADMIN_PASSWORD_NOTE=""
if [ ! -f .env ]; then
  cp .env.example .env
  ADMIN_PASSWORD="$(openssl rand -base64 18 | tr -d '/+=' | cut -c1-16)"
  sed -i \
    -e "s|^CRM_DOMAIN=.*|CRM_DOMAIN=${DOMAIN}|" \
    -e "s|^DJANGO_SECRET_KEY=.*|DJANGO_SECRET_KEY=$(openssl rand -hex 48)|" \
    -e "s|^DJANGO_ALLOWED_HOSTS=.*|DJANGO_ALLOWED_HOSTS=${DOMAIN}|" \
    -e "s|^DJANGO_CSRF_TRUSTED_ORIGINS=.*|DJANGO_CSRF_TRUSTED_ORIGINS=https://${DOMAIN}|" \
    -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(openssl rand -hex 24)|" \
    -e "s|^CRM_ADMIN_PASSWORD=.*|CRM_ADMIN_PASSWORD=${ADMIN_PASSWORD}|" \
    .env
  chmod 600 .env
  ADMIN_PASSWORD_NOTE="رمز اولیه مدیر: ${ADMIN_PASSWORD}   (پس از اولین ورود از صفحه پروفایل عوضش کنید)"
else
  echo "فایل .env از قبل وجود دارد؛ تغییری داده نشد."
fi

say "۳/۵ دریافت Imageها و ساخت (چند دقیقه طول می‌کشد)"
if ! docker compose pull db redis; then
  fail "دریافت Image از Docker Hub ممکن نشد. دوباره با میرور اجرا کنید:
  sudo DOCKER_MIRROR=https://docker.arvancloud.ir bash deploy/install-ubuntu.sh ${DOMAIN}"
fi
docker compose up -d --build

say "۴/۵ انتظار برای آماده شدن سرویس‌ها"
for i in $(seq 1 60); do
  if curl -fsSk --max-time 5 --resolve "${DOMAIN}:443:127.0.0.1" "https://${DOMAIN}/api/v1/health" >/tmp/crm-health 2>/dev/null; then
    break
  fi
  [ "$i" -eq 60 ] && { docker compose ps; docker compose logs --tail=80 backend; fail "سرویس پس از ۵ دقیقه آماده نشد. کل خروجی را بفرستید."; }
  sleep 5
done

say "۵/۵ بررسی سلامت"
cat /tmp/crm-health; echo
docker compose ps

printf '\n✅ نصب کامل شد.\nآدرس: https://%s\nنام کاربری مدیر: %s\n%s\n' \
  "$DOMAIN" "$(grep '^CRM_ADMIN_USERNAME=' .env | cut -d= -f2)" "$ADMIN_PASSWORD_NOTE"
case "$DOMAIN" in
  *[a-zA-Z]*) ;;
  *) echo "توجه: چون با IP نصب شده، مرورگر هشدار گواهی می‌دهد؛ برای آزمایش «ادامه» را بزنید. با دامنه واقعی گواهی معتبر خودکار گرفته می‌شود." ;;
esac
