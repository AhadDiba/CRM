#!/usr/bin/env bash
# بکاپ دستی: sudo bash /opt/crm/deploy/backup.sh
set -euo pipefail
DEPLOY_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=deploy/_common.sh
. "$DEPLOY_DIR/_common.sh"
require_root
INSTALL_DIR="$(dirname "$DEPLOY_DIR")"
say "گرفتن بکاپ از نسخه $(cat "$INSTALL_DIR/VERSION" 2>/dev/null || echo نامشخص)"
target="$(make_backup "$INSTALL_DIR" manual | tail -n1)"
printf '\n✅ بکاپ در %s ذخیره شد.\n' "$target"
ls -lh "$target"
