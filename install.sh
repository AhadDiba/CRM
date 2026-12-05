#!/usr/bin/env bash
# نصب یا آپدیت CRM با یک دستور، مستقیم از GitHub (Ubuntu 22.04/24.04 یا Ubuntu داخل WSL ویندوز):
#
#   curl -fsSL https://raw.githubusercontent.com/AhadDiba/CRM/main/install.sh | sudo bash
#
# با دامنه یا IP مشخص:
#   curl -fsSL https://raw.githubusercontent.com/AhadDiba/CRM/main/install.sh | sudo bash -s -- crm.company.ir
#
# متغیرهای اختیاری (قبل از bash، مثلاً: ... | sudo DOCKER_MIRROR=https://docker.arvancloud.ir bash):
#   DOCKER_MIRROR   میرور Docker Hub (برای سرورهای داخل ایران)
#   CRM_REF         شاخه یا تگ GitHub (پیش‌فرض main)
#   CRM_DIR         مسیر نصب (پیش‌فرض /opt/crm)
#
# اگر CRM از قبل نصب باشد، همین دستور آن را با update.sh آپدیت می‌کند (بکاپ، Migration و برگشت خودکار).
set -euo pipefail

REPO="${CRM_REPO:-AhadDiba/CRM}"
REF="${CRM_REF:-main}"
CRM_DIR="${CRM_DIR:-/opt/crm}"
ARCHIVE_URL="${CRM_ARCHIVE_URL:-https://codeload.github.com/${REPO}/tar.gz/${REF}}"
DOMAIN="${1:-${CRM_DOMAIN:-}}"

say() { printf '\n==> %s\n' "$*"; }
fail() { printf '\n[خطا] %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || fail "با sudo اجرا کنید:  curl -fsSL https://raw.githubusercontent.com/${REPO}/main/install.sh | sudo bash"
[ -r /etc/os-release ] && . /etc/os-release
[ "${ID:-}" = "ubuntu" ] || fail "این اسکریپت برای Ubuntu است (سیستم فعلی: ${PRETTY_NAME:-نامشخص}). روی ویندوز، دستور را داخل Ubuntu روی WSL اجرا کنید."

say "دریافت کد از github.com/${REPO} (${REF})"
need=()
for cmd in curl tar zip unzip; do command -v "$cmd" >/dev/null 2>&1 || need+=("$cmd"); done
if [ "${#need[@]}" -gt 0 ]; then
  apt-get update -y >/dev/null
  apt-get install -y "${need[@]}" >/dev/null
fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
curl -fsSL --retry 3 "$ARCHIVE_URL" -o "$WORK/src.tgz" \
  || fail "دانلود از GitHub ممکن نشد. اگر مخزن خصوصی است، آن را Public کنید یا از روش فایل zip در INSTALL.md استفاده کنید."
mkdir -p "$WORK/src"
tar xzf "$WORK/src.tgz" -C "$WORK/src" --strip-components=1
[ -f "$WORK/src/deploy/install-ubuntu.sh" ] && [ -f "$WORK/src/VERSION" ] || fail "محتوای دانلودشده نسخه معتبر CRM نیست."
VERSION="$(cat "$WORK/src/VERSION")"
echo "نسخه دریافت‌شده: $VERSION"

if [ -f "$CRM_DIR/deploy/.env" ]; then
  say "CRM در $CRM_DIR نصب است؛ آپدیت به نسخه $VERSION"
  # update.sh بسته zip با پوشه بالایی crm/ می‌گیرد
  mv "$WORK/src" "$WORK/crm"
  (cd "$WORK" && zip -qr crm.zip crm)
  cp "$WORK/crm.zip" "$(dirname "$CRM_DIR")/crm-${VERSION}.zip"
  updater="$CRM_DIR/deploy/update.sh"
  [ -f "$updater" ] || updater="$WORK/crm/deploy/update.sh"
  bash "$updater" "$(dirname "$CRM_DIR")/crm-${VERSION}.zip"
  exit $?
fi

say "نصب تازه در $CRM_DIR"
if [ -e "$CRM_DIR" ] && [ -n "$(ls -A "$CRM_DIR" 2>/dev/null)" ]; then
  fail "$CRM_DIR وجود دارد ولی نصب کامل نیست (deploy/.env ندارد). آن را بررسی یا جابه‌جا کنید و دوباره اجرا کنید."
fi
mkdir -p "$(dirname "$CRM_DIR")"
rm -rf "$CRM_DIR"
mv "$WORK/src" "$CRM_DIR"
bash "$CRM_DIR/deploy/install-ubuntu.sh" ${DOMAIN:+"$DOMAIN"}
