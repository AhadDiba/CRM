#!/usr/bin/env bash
# دریافت یک‌باره فونت Vazirmatn از مخزن رسمی برای قرار دادن داخل پروژه (در زمان توسعه، نه زمان اجرا).
set -euo pipefail

VERSION="${VAZIRMATN_VERSION:-33.003}"
DEST="$(cd "$(dirname "$0")/.." && pwd)/frontend/src/assets/fonts"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

curl -fsSL -o "$TMP/vazirmatn.zip" \
  "https://github.com/rastikerdar/vazirmatn/releases/download/v${VERSION}/vazirmatn-v${VERSION}.zip"
unzip -q "$TMP/vazirmatn.zip" -d "$TMP/v"
FILE="$(find "$TMP/v" -path '*fonts/webfonts/Vazirmatn\[wght\].woff2' | head -n1)"
if [ -z "$FILE" ]; then
  echo "فایل Vazirmatn[wght].woff2 در بسته پیدا نشد." >&2
  exit 1
fi
cp "$FILE" "$DEST/Vazirmatn[wght].woff2"
cp "$(find "$TMP/v" -name 'OFL.txt' | head -n1)" "$DEST/OFL.txt" 2>/dev/null || true
echo "فونت در $DEST قرار گرفت."
