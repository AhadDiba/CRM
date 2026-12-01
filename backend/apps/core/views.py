from django.conf import settings
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .exceptions import MESSAGES_FA


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    """وضعیت کلی سرویس برای Health Check. اطلاعات داخلی افشا نمی‌شود."""
    checks = {"database": _check_database(), "cache": _check_cache()}
    ok = all(checks.values())
    return Response(
        {"status": "ok" if ok else "degraded", "version": settings.APP_VERSION, "checks": checks},
        status=200 if ok else 503,
    )


def _check_database() -> bool:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return True
    except Exception:  # noqa: BLE001
        return False


def _check_cache() -> bool:
    from django.core.cache import cache

    try:
        cache.set("health:ping", "1", 5)
        return cache.get("health:ping") == "1"
    except Exception:  # noqa: BLE001
        return False


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def csrf(request):
    """Cookie توکن CSRF را تنظیم می‌کند تا Frontend پیش از ورود آن را داشته باشد."""
    return Response({"ok": True})


def csrf_failure(request, reason=""):
    return JsonResponse(
        {"code": "csrf_failed", "message": "نشست امنیتی منقضی شده است. صفحه را دوباره بارگذاری کنید.", "fields": {}},
        status=403,
    )


def not_found(request, exception=None):
    return JsonResponse({"code": "not_found", "message": MESSAGES_FA["not_found"], "fields": {}}, status=404)


def server_error(request):
    return JsonResponse({"code": "server_error", "message": MESSAGES_FA["server_error"], "fields": {}}, status=500)
