"""Exception Handler مرکزی: همه خطاها با قالب یکسان و پیام فارسی برمی‌گردند.

قالب پاسخ: {"code": "...", "message": "پیام فارسی", "fields": {"field": ["پیام"]}}
"""

import logging
import math

from django.core.exceptions import PermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_handler

from .errors import DomainError

logger = logging.getLogger(__name__)

MESSAGES_FA = {
    "not_authenticated": "برای ادامه باید وارد سیستم شوید.",
    "authentication_failed": "احراز هویت ناموفق بود.",
    "permission_denied": "شما مجوز انجام این عملیات را ندارید.",
    "not_found": "مورد درخواستی پیدا نشد.",
    "method_not_allowed": "این عملیات مجاز نیست.",
    "throttled": "تعداد درخواست‌ها بیش از حد مجاز است. کمی بعد دوباره تلاش کنید.",
    "parse_error": "داده ارسالی قابل خواندن نیست.",
    "unsupported_media_type": "نوع داده ارسالی پشتیبانی نمی‌شود.",
    "invalid": "اطلاعات واردشده معتبر نیست.",
    "server_error": "خطای داخلی سرور رخ داد. لطفاً دوباره تلاش کنید.",
}

FIELD_MESSAGES_FA = {
    "required": "این فیلد الزامی است.",
    "blank": "این فیلد نمی‌تواند خالی باشد.",
    "null": "این فیلد نمی‌تواند خالی باشد.",
    "max_length": "طول این فیلد بیش از حد مجاز است.",
    "min_length": "طول این فیلد کمتر از حد مجاز است.",
    "invalid": "مقدار واردشده معتبر نیست.",
    "invalid_choice": "گزینه انتخاب‌شده معتبر نیست.",
    "does_not_exist": "مورد انتخاب‌شده وجود ندارد.",
    "unique": "این مقدار قبلاً ثبت شده است.",
    "not_a_list": "باید فهرستی از مقادیر ارسال شود.",
    "date": "تاریخ واردشده معتبر نیست.",
}


def _translate_detail(detail):
    """ErrorDetailهای DRF را به پیام فارسی تبدیل می‌کند؛ پیام‌های فارسی خودمان دست‌نخورده می‌مانند."""
    if isinstance(detail, list):
        return [_translate_detail(d) for d in detail]
    if isinstance(detail, dict):
        return {k: _translate_detail(v) for k, v in detail.items()}
    code = getattr(detail, "code", None)
    text = str(detail)
    if _is_persian(text):
        return text
    return FIELD_MESSAGES_FA.get(code, FIELD_MESSAGES_FA["invalid"])


def _is_persian(text: str) -> bool:
    return any("؀" <= ch <= "ۿ" for ch in text)


def _fa_digits(value) -> str:
    return str(value).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


def _payload(code: str, message: str, fields: dict | None = None) -> dict:
    return {"code": code, "message": message, "fields": fields or {}}


def exception_handler(exc, context):
    if isinstance(exc, DomainError):
        return Response(_payload(exc.code, exc.message, exc.fields), status=exc.status_code)

    if isinstance(exc, DjangoValidationError):
        exc = exceptions.ValidationError(detail=getattr(exc, "message_dict", None) or exc.messages)
    elif isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, PermissionDenied):
        exc = exceptions.PermissionDenied()

    response = drf_handler(exc, context)
    if response is None:
        logger.exception("خطای پیش‌بینی‌نشده", exc_info=exc)
        return Response(_payload("server_error", MESSAGES_FA["server_error"]), status=500)

    if isinstance(exc, exceptions.ValidationError):
        detail = exc.detail
        fields = {}
        message = MESSAGES_FA["invalid"]
        if isinstance(detail, dict):
            fields = _translate_detail(detail)
            non_field = fields.pop("non_field_errors", None)
            if non_field:
                message = non_field[0]
        elif isinstance(detail, list) and detail:
            message = _translate_detail(detail)[0]
        response.data = _payload("invalid", message, fields)
        return response

    code = getattr(exc, "default_code", "invalid")
    if isinstance(exc, exceptions.Throttled):
        message = MESSAGES_FA["throttled"]
        if exc.wait:
            message = f"تعداد درخواست‌ها بیش از حد مجاز است. {_fa_digits(math.ceil(exc.wait))} ثانیه دیگر دوباره تلاش کنید."
        response.data = _payload("throttled", message)
        return response
    if isinstance(exc, exceptions.NotAuthenticated):
        response.status_code = status.HTTP_401_UNAUTHORIZED
        code = "not_authenticated"
    raw = str(getattr(exc, "detail", ""))
    # پیام پیش‌فرض DRF (حتی اگر با fa-ir ترجمه شده باشد) با پیام یکدست خودمان جایگزین می‌شود؛
    # فقط پیام سفارشی فارسی که View صریحاً داده حفظ می‌شود.
    is_default = raw == str(getattr(exc, "default_detail", ""))
    if _is_persian(raw) and not (is_default and code in MESSAGES_FA):
        message = raw
    else:
        message = MESSAGES_FA.get(code, MESSAGES_FA["invalid"])
    response.data = _payload(code, message)
    return response
