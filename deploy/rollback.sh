#!/usr/bin/env bash
# برگشت به یک بکاپ (کد، تنظیمات، دیتابیس و فایل‌های پیوست):
#   sudo bash /opt/crm/deploy/rollback.sh                 ← فهرست بکاپ‌ها
#   sudo bash /opt/crm/deploy/rollback.sh <پوشه بکاپ>     ← برگشت به آن بکاپ
set -euo pipefail

if [ -z "${CRM_UPDATE_REEXEC:-}" ]; then
  SELF_DIR="$(cd "$(dirname "$0")" && pwd)"
  TMP_SCRIPTS="$(mktemp -d)"
  cp "$SELF_DIR/rollback.sh" "$SELF_DIR/_common.sh" "$TMP_SCRIPTS/"
  CRM_UPDATE_REEXEC=1 CRM_INSTALL_DIR="$(dirname "$SELF_DIR")" exec bash "$TMP_SCRIPTS/rollback.sh" "$@"
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=deploy/_common.sh
. "$SCRIPT_DIR/_common.sh"
require_root
trap 'rm -rf "$SCRIPT_DIR"' EXIT
INSTALL_DIR="${CRM_INSTALL_DIR:?}"
TARGET="${1:-}"

if [ -z "$TARGET" ]; then
  echo "بکاپ‌های موجود (جدیدترین آخر):"
  find "$BACKUP_ROOT" -mindepth 1 -maxdepth 1 -type d -name '20*' | sort || true
  echo
  echo "برای برگشت: sudo bash $INSTALL_DIR/deploy/rollback.sh <مسیر یکی از پوشه‌های بالا>"
  exit 0
fi
[ -s "$TARGET/db.dump" ] && [ -s "$TARGET/code.tgz" ] || fail "$TARGET بکاپ کامل نیست (db.dump یا code.tgz ندارد)."
if [ -f "$TARGET/SHA256SUMS" ]; then
  (cd "$TARGET" && sha256sum --quiet -c SHA256SUMS) || fail "بکاپ آسیب دیده است (SHA256 مطابقت ندارد)."
fi

VERSION="$(cat "$TARGET/VERSION" 2>/dev/null || echo نامشخص)"
echo "برگشت به نسخه $VERSION از بکاپ $TARGET"
echo "همه تغییرات بعد از زمان این بکاپ (تسک‌ها، گزارش‌ها، کاربران و ...) از بین می‌روند."
if [ "${CRM_YES:-}" != "1" ]; then
  read -r -p "برای ادامه بنویسید yes: " answer
  [ "$answer" = "yes" ] || fail "لغو شد. هیچ تغییری داده نشد."
fi

say "۱/۴ بکاپ ایمنی از وضعیت فعلی"
SAFETY="$(make_backup "$INSTALL_DIR" "before-rollback" | tail -n1)"
echo "بکاپ ایمنی: $SAFETY"

say "۲/۴ بازگردانی کد و تنظیمات"
dc "$INSTALL_DIR" down --remove-orphans
rm -rf "${INSTALL_DIR}.before-rollback"
mv "$INSTALL_DIR" "${INSTALL_DIR}.before-rollback"
tar xzf "$TARGET/code.tgz" -C "$(dirname "$INSTALL_DIR")"
[ -d "$INSTALL_DIR" ] || fail "بازگردانی کد ناموفق بود؛ نسخه قبلی در ${INSTALL_DIR}.before-rollback است."

say "۳/۴ بازگردانی دیتابیس و فایل‌ها"
dc "$INSTALL_DIR" build
restore_db "$INSTALL_DIR" "$TARGET/db.dump"
dc "$INSTALL_DIR" up -d
restore_media "$INSTALL_DIR" "$TARGET/media.tgz"

say "۴/۴ بررسی سلامت"
wait_healthy "$INSTALL_DIR" 300 || fail "سیستم پس از برگشت سالم بالا نیامد. بکاپ ایمنی: $SAFETY"
printf '\n✅ سیستم به نسخه %s برگشت.\n' "$VERSION"
