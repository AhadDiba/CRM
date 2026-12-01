import pytest
from rest_framework.test import APIClient

from apps.audit.models import AuditLog

from .conftest import PASSWORD

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login"


def test_login_success_returns_profile_and_permissions(client, admin_user):
    res = client.post(LOGIN, {"username": "ADMIN", "password": PASSWORD}, format="json")
    assert res.status_code == 200
    assert res.data["username"] == "admin"
    assert res.data["is_super_admin"] is True
    assert res.data["permissions"]["user.manage"] == "all"
    assert client.get("/api/v1/auth/me").status_code == 200


def test_login_wrong_password_persian_message(client, admin_user):
    res = client.post(LOGIN, {"username": "admin", "password": "wrong"}, format="json")
    assert res.status_code == 400
    assert res.data["code"] == "invalid_credentials"
    assert res.data["message"] == "نام کاربری یا رمز عبور اشتباه است."


def test_login_locks_after_repeated_failures(client, admin_user, settings):
    for _ in range(settings.LOGIN_MAX_ATTEMPTS):
        client.post(LOGIN, {"username": "admin", "password": "wrong"}, format="json")
    res = client.post(LOGIN, {"username": "admin", "password": PASSWORD}, format="json")
    assert res.status_code == 400
    assert res.data["code"] == "login_locked"


def test_inactive_user_cannot_login(client, standard_user):
    standard_user.is_active = False
    standard_user.save()
    res = client.post(LOGIN, {"username": "ali", "password": PASSWORD}, format="json")
    assert res.status_code == 400


def test_login_requires_csrf_token(admin_user):
    strict = APIClient(enforce_csrf_checks=True)
    res = strict.post(LOGIN, {"username": "admin", "password": PASSWORD}, format="json")
    assert res.status_code == 403
    assert res.data["code"] == "csrf_failed"
    strict.get("/api/v1/auth/csrf")
    token = strict.cookies["crm_csrftoken"].value
    res = strict.post(LOGIN, {"username": "admin", "password": PASSWORD}, format="json", HTTP_X_CSRFTOKEN=token)
    assert res.status_code == 200


def test_unauthenticated_request_gets_401_in_persian(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401
    assert res.data["code"] == "not_authenticated"
    assert "وارد" in res.data["message"]


def test_logout(client, admin_user):
    client.post(LOGIN, {"username": "admin", "password": PASSWORD}, format="json")
    assert client.post("/api/v1/auth/logout").status_code == 204
    assert client.get("/api/v1/auth/me").status_code in (401, 403)


def test_change_own_password(client, standard_user):
    client.post(LOGIN, {"username": "ali", "password": PASSWORD}, format="json")
    bad = client.post(
        "/api/v1/auth/change-password", {"current_password": "x", "new_password": "N3w-Strong-Pass"}, format="json"
    )
    assert bad.status_code == 400
    ok = client.post(
        "/api/v1/auth/change-password",
        {"current_password": PASSWORD, "new_password": "N3w-Strong-Pass"},
        format="json",
    )
    assert ok.status_code == 204
    standard_user.refresh_from_db()
    assert standard_user.check_password("N3w-Strong-Pass")


def test_audit_log_never_stores_password(client, admin_user):
    client.post(LOGIN, {"username": "admin", "password": "wrong-secret-pw"}, format="json")
    client.post(LOGIN, {"username": "admin", "password": PASSWORD}, format="json")
    actions = list(AuditLog.objects.values_list("action", flat=True))
    assert "auth.login" in actions and "auth.login_failed" in actions
    dump = str(list(AuditLog.objects.values("metadata")))
    assert "wrong-secret-pw" not in dump and PASSWORD not in dump


def test_theme_is_saved(user_client, standard_user):
    res = user_client.put("/api/v1/auth/me/theme", {"theme": "dark"}, format="json")
    assert res.status_code == 200
    standard_user.refresh_from_db()
    assert standard_user.theme == "dark"


def test_throttled_message_is_persian_with_persian_digits():
    from rest_framework import exceptions

    from apps.core.exceptions import exception_handler

    res = exception_handler(exceptions.Throttled(wait=3.2), {})
    assert res.status_code == 429
    assert res.data["code"] == "throttled"
    assert "۴ ثانیه" in res.data["message"]
