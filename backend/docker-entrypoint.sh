#!/bin/sh
# آماده‌سازی Idempotent: انتظار برای دیتابیس، migrate، همگام‌سازی نقش‌ها و ساخت مدیر اولیه در صورت نبود.
set -eu

echo "در انتظار دیتابیس..."
i=0
until pg_isready -h "${POSTGRES_HOST:-db}" -p "${POSTGRES_PORT:-5432}" -U "${POSTGRES_USER:-crm}" >/dev/null 2>&1; do
  i=$((i + 1))
  if [ "$i" -ge 60 ]; then
    echo "دیتابیس در دسترس نیست." >&2
    exit 1
  fi
  sleep 1
done

if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
  python manage.py migrate --noinput
  python manage.py bootstrap
fi

exec "$@"
