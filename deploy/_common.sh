# توابع مشترک اسکریپت‌های نصب، آپدیت، بکاپ و برگشت. مستقیم اجرا نمی‌شود.
# shellcheck shell=bash

BACKUP_ROOT="${CRM_BACKUP_ROOT:-/opt/crm-backups}"
KEEP_BACKUPS="${CRM_KEEP_BACKUPS:-10}"

say() { printf '\n==> %s\n' "$*"; }
warn() { printf '[هشدار] %s\n' "$*" >&2; }
fail() { printf '\n[خطا] %s\n' "$*" >&2; exit 1; }

require_root() { [ "$(id -u)" -eq 0 ] || fail "اسکریپت را با sudo یا کاربر root اجرا کنید."; }

# مقدار یک کلید از فایل .env (بدون اجرای فایل)
env_get() { grep -E "^$1=" "$2" 2>/dev/null | tail -n1 | cut -d= -f2-; }

env_set() {
  local key="$1" value="$2" file="$3"
  if grep -qE "^${key}=" "$file"; then
    sed -i "s|^${key}=.*|${key}=${value}|" "$file"
  else
    printf '%s=%s\n' "$key" "$value" >> "$file"
  fi
}

# compose همیشه از پوشه deploy همان نسخه اجرا می‌شود
dc() { (cd "$1/deploy" && docker compose "${@:2}"); }

wait_healthy() {
  local dir="$1" timeout="${2:-300}" domain waited=0
  domain="$(env_get CRM_DOMAIN "$dir/deploy/.env")"
  domain="${domain:-localhost}"
  local port
  port="$(env_get HTTPS_PORT "$dir/deploy/.env")"
  port="${port:-443}"
  while [ "$waited" -lt "$timeout" ]; do
    if curl -fsSk --max-time 5 --resolve "${domain}:${port}:127.0.0.1" "https://${domain}:${port}/api/v1/health" 2>/dev/null | grep -q '"status":"ok"'; then
      return 0
    fi
    sleep 5
    waited=$((waited + 5))
  done
  return 1
}

# بکاپ کامل: دیتابیس (pg_dump)، فایل‌های پیوست و کد/تنظیمات فعلی. مسیر بکاپ را چاپ می‌کند.
make_backup() {
  local dir="$1" label="$2"
  local env_file="$dir/deploy/.env" version stamp target
  version="$(cat "$dir/VERSION" 2>/dev/null || env_get CRM_VERSION "$env_file")"; version="${version:-unknown}"
  stamp="$(date +%Y%m%d-%H%M%S)"
  target="$BACKUP_ROOT/${stamp}_v${version}_${label}"
  mkdir -p "$target"
  chmod 700 "$BACKUP_ROOT" "$target"
  local db user
  db="$(env_get POSTGRES_DB "$env_file")"; db="${db:-crm}"
  user="$(env_get POSTGRES_USER "$env_file")"; user="${user:-crm}"

  dc "$dir" exec -T db pg_dump -U "$user" -d "$db" -Fc > "$target/db.dump" \
    || { rm -rf "$target"; fail "بکاپ دیتابیس ناموفق بود؛ هیچ تغییری داده نشد."; }
  [ -s "$target/db.dump" ] || { rm -rf "$target"; fail "فایل بکاپ دیتابیس خالی است؛ هیچ تغییری داده نشد."; }
  dc "$dir" exec -T backend tar czf - -C /data/media . > "$target/media.tgz" \
    || warn "بکاپ فایل‌های پیوست ناموفق بود (دیتابیس بکاپ گرفته شد)."
  tar czf "$target/code.tgz" -C "$(dirname "$dir")" "$(basename "$dir")"
  echo "$version" > "$target/VERSION"
  (cd "$target" && sha256sum db.dump media.tgz code.tgz > SHA256SUMS 2>/dev/null || true)
  prune_backups
  echo "$target"
}

prune_backups() {
  # فقط بکاپ‌های قدیمی‌تر از KEEP_BACKUPS عدد آخر پاک می‌شوند
  local old
  old="$(find "$BACKUP_ROOT" -mindepth 1 -maxdepth 1 -type d -name '20*' | sort | head -n -"$KEEP_BACKUPS")"
  [ -n "$old" ] && echo "$old" | xargs -r rm -rf
  return 0
}

restore_db() {
  local dir="$1" dump="$2"
  local env_file="$dir/deploy/.env" db user
  db="$(env_get POSTGRES_DB "$env_file")"; db="${db:-crm}"
  user="$(env_get POSTGRES_USER "$env_file")"; user="${user:-crm}"
  [ -s "$dump" ] || fail "فایل بکاپ دیتابیس پیدا نشد: $dump"
  dc "$dir" stop backend caddy >/dev/null 2>&1 || true
  dc "$dir" up -d db
  for _ in $(seq 1 30); do dc "$dir" exec -T db pg_isready -U "$user" >/dev/null 2>&1 && break; sleep 2; done
  dc "$dir" exec -T db psql -v ON_ERROR_STOP=1 -U "$user" -d postgres \
    -c "DROP DATABASE IF EXISTS \"$db\" WITH (FORCE);" -c "CREATE DATABASE \"$db\" OWNER \"$user\";"
  dc "$dir" exec -T db pg_restore -U "$user" -d "$db" --no-owner --exit-on-error < "$dump"
}

restore_media() {
  local dir="$1" archive="$2"
  [ -s "$archive" ] || { warn "بکاپ فایل‌های پیوست وجود ندارد؛ از این مرحله گذشتیم."; return 0; }
  dc "$dir" exec -T backend tar xzf - -C /data/media < "$archive"
}
