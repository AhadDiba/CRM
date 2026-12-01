"""خواندن امن متغیرهای محیطی بدون وابستگی خارجی."""

import os

from django.core.exceptions import ImproperlyConfigured

_MISSING = object()


def _read(name: str) -> str | None:
    # پشتیبانی از Docker Secrets: اگر NAME_FILE تعریف شده باشد، مقدار از فایل خوانده می‌شود
    file_path = os.environ.get(f"{name}_FILE")
    if file_path:
        with open(file_path, encoding="utf-8") as fh:
            return fh.read().strip()
    return os.environ.get(name)


def env(name: str, default=_MISSING, *, required: bool = False) -> str:
    value = _read(name)
    if value is None or value == "":
        if required:
            raise ImproperlyConfigured(f"متغیر محیطی {name} تعریف نشده است.")
        return "" if default is _MISSING else default
    return value


def env_bool(name: str, default: bool = False) -> bool:
    value = _read(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_int(name: str, default: int) -> int:
    value = _read(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ImproperlyConfigured(f"مقدار {name} باید عدد باشد.") from exc


def env_list(name: str, default: list[str]) -> list[str]:
    value = _read(name)
    if value is None or value.strip() == "":
        return default
    return [item.strip() for item in value.split(",") if item.strip()]
