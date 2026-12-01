"""فیلتر لاگ برای جلوگیری از ثبت رمز عبور، توکن و کلیدهای حساس."""

import logging
import re

SENSITIVE_KEYS = ("password", "passwd", "secret", "token", "csrf", "session", "authorization", "cookie")

_PATTERN = re.compile(
    r"(?i)(" + "|".join(SENSITIVE_KEYS) + r")([\"']?\s*[:=]\s*[\"']?)([^\s,\"'&}]+)"
)


def redact(text: str) -> str:
    return _PATTERN.sub(r"\1\2***", text)


def is_sensitive_key(key: str) -> bool:
    lowered = key.lower()
    return any(s in lowered for s in SENSITIVE_KEYS)


class RedactSecretsFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:  # noqa: BLE001
            return True
        redacted = redact(message)
        if redacted != message:
            record.msg = redacted
            record.args = ()
        return True
