#!/usr/bin/env bash
# آپدیت محلی با یک فایل zip، بدون GitHub:
#   sudo bash /opt/crm/deploy/update.sh /opt/crm.zip
#
# مراحل: بررسی بسته ← بکاپ کامل ← ساخت نسخه جدید (نسخه فعلی هنوز در حال اجراست) ← جایگزینی ←
#        Migration ← بررسی سلامت ← در صورت شکست، برگشت خودکار کد و دیتابیس به حالت قبل.
set -euo pipefail

# اسکریپت از روی نسخه‌ای اجرا می‌شود که در حین آپدیت جابه‌جا می‌شود؛ پس ابتدا یک کپی موقت اجرا می‌کنیم.
if [ -z "${CRM_UPDATE_REEXEC:-}" ]; then
  SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
  TMP_SCRIPTS="$(mktemp -d)"
  cp "$SELF_DIR/update.sh" "$SELF_DIR/_common.sh" "$TMP_SCRIPTS/"
  CRM_UPDATE_REEXEC=1 CRM_INSTALL_DIR="$(dirname "$SELF_DIR")" exec bash "$TMP_SCRIPTS/update.sh" "$@"
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=deploy/_common.sh
. "$SCRIPT_DIR/_common.sh"
require_root

ZIP="${1:-}"
INSTALL_DIR="${CRM_INSTALL_DIR:?}"
[ -n "$ZIP" ] || fail "مسیر فایل بسته را بدهید. مثال: sudo bash $INSTALL_DIR/deploy/update.sh /opt/crm.zip"
[ -f "$ZIP" ] || fail "فایل $ZIP پیدا نشد."
[ -f "$INSTALL_DIR/deploy/.env" ] || fail "نصب فعلی در $INSTALL_DIR پیدا نشد (deploy/.env وجود ندارد). برای نصب اول از install-ubuntu.sh استفاده کنید."
command -v unzip >/dev/null || apt-get install -y unzip >/dev/null

say "۱/۶ بررسی بسته"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK" "$SCRIPT_DIR"' EXIT
unzip -tq "$ZIP" >/dev/null || fail "فایل zip خراب است."
unzip -q "$ZIP" -d "$WORK"
NEW="$WORK/crm"
for f in VERSION deploy/docker-compose.yml backend/manage.py frontend/package.json; do
  [ -e "$NEW/$f" ] || fail "این بسته نسخه معتبر CRM نیست ($f ندارد)."
done
OLD_VERSION="$(cat "$INSTALL_DIR/VERSION" 2>/dev/null || echo 0.1.0)"
NEW_VERSION="$(cat "$NEW/VERSION")"
echo "نسخه فعلی: $OLD_VERSION   →   نسخه جدید: $NEW_VERSION"
if [ "$OLD_VERSION" = "$NEW_VERSION" ] && [ "${CRM_FORCE:-}" != "1" ]; then
  fail "این نسخه همین الان نصب است. برای نصب دوباره: sudo CRM_FORCE=1 bash ... "
fi

say "۲/۶ بکاپ کامل از نسخه فعلی"
BACKUP="$(make_backup "$INSTALL_DIR" "before-$NEW_VERSION" | tail -n1)"
echo "بکاپ: $BACKUP"

say "۳/۶ آماده‌سازی نسخه جدید (تنظیمات فعلی حفظ می‌شود)"
cp -a "$INSTALL_DIR/deploy/.env" "$NEW/deploy/.env"
env_set CRM_VERSION "$NEW_VERSION" "$NEW/deploy/.env"
STAGED="${INSTALL_DIR}.new"
PREVIOUS="${INSTALL_DIR}.previous"
rm -rf "$STAGED"
mv "$NEW" "$STAGED"

say "۴/۶ ساخت Imageهای نسخه جدید (سیستم فعلی هنوز در حال کار است)"
dc "$STAGED" build || { rm -rf "$STAGED"; fail "ساخت نسخه جدید ناموفق بود. هیچ تغییری روی سیستم فعلی داده نشد."; }

rollback() {
  warn "آپدیت ناموفق بود؛ برگشت به نسخه $OLD_VERSION ..."
  dc "$INSTALL_DIR" logs --tail=60 backend > "$BACKUP/failed-update-backend.log" 2>&1 || true
  dc "$INSTALL_DIR" down --remove-orphans || true
  rm -rf "${INSTALL_DIR}.failed"
  mv "$INSTALL_DIR" "${INSTALL_DIR}.failed"
  mv "$PREVIOUS" "$INSTALL_DIR"
  restore_db "$INSTALL_DIR" "$BACKUP/db.dump"
  dc "$INSTALL_DIR" up -d
  if wait_healthy "$INSTALL_DIR" 300; then
    fail "آپدیت انجام نشد و سیستم به نسخه $OLD_VERSION برگشت و سالم است.
لاگ خطا: $BACKUP/failed-update-backend.log  — این فایل را برای پشتیبانی بفرستید."
  fi
  fail "برگشت خودکار هم سالم بالا نیامد. با این دستور وضعیت را ببینید و خروجی را بفرستید:
  cd $INSTALL_DIR/deploy && docker compose ps && docker compose logs --tail=100"
}

say "۵/۶ جایگزینی و اجرای Migration"
rm -rf "$PREVIOUS"
dc "$INSTALL_DIR" stop caddy backend
mv "$INSTALL_DIR" "$PREVIOUS"
mv "$STAGED" "$INSTALL_DIR"
dc "$INSTALL_DIR" up -d --remove-orphans || rollback

say "۶/۶ بررسی سلامت"
wait_healthy "$INSTALL_DIR" 300 || rollback

printf '\n✅ آپدیت به نسخه %s با موفقیت انجام شد.\n' "$NEW_VERSION"
printf 'بکاپ پیش از آپدیت: %s\n' "$BACKUP"
printf 'برای برگشت دستی به نسخه قبل: sudo bash %s/deploy/rollback.sh %s\n' "$INSTALL_DIR" "$BACKUP"
