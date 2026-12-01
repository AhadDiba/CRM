from datetime import timedelta

import pytest
from django.utils import timezone

from apps.announcements.models import Announcement

pytestmark = pytest.mark.django_db


def _make(author, **kw):
    data = {"title": "عنوان", "body": "متن", "author": author, **kw}
    return Announcement.objects.create(**data)


def test_only_active_announcements_visible_to_users(user_client, admin_user):
    now = timezone.now()
    _make(admin_user, title="فعال")
    _make(admin_user, title="منقضی", publish_at=now - timedelta(days=2), expire_at=now - timedelta(days=1))
    _make(admin_user, title="آینده", publish_at=now + timedelta(days=1))
    _make(admin_user, title="حذف‌شده", is_deleted=True)
    titles = [a["title"] for a in user_client.get("/api/v1/announcements").data["results"]]
    assert titles == ["فعال"]


def test_pinned_first(user_client, admin_user):
    now = timezone.now()
    _make(admin_user, title="قدیمی سنجاق", is_pinned=True, publish_at=now - timedelta(days=3))
    _make(admin_user, title="جدید")
    titles = [a["title"] for a in user_client.get("/api/v1/announcements").data["results"]]
    assert titles == ["قدیمی سنجاق", "جدید"]


def test_admin_crud_and_author(admin_client, admin_user):
    res = admin_client.post("/api/v1/announcements", {"title": "جلسه", "body": "ساعت ۱۰"}, format="json")
    assert res.status_code == 201
    assert res.data["author_name"] == admin_user.full_name
    pk = res.data["id"]
    assert admin_client.patch(f"/api/v1/announcements/{pk}", {"title": "جلسه مهم"}, format="json").data["title"] == "جلسه مهم"
    assert admin_client.post(f"/api/v1/announcements/{pk}/pin").data["is_pinned"] is True
    assert admin_client.delete(f"/api/v1/announcements/{pk}").status_code == 204
    assert admin_client.get(f"/api/v1/announcements/{pk}").status_code == 404


def test_expire_must_be_after_publish(admin_client):
    now = timezone.now()
    res = admin_client.post(
        "/api/v1/announcements",
        {"title": "x", "body": "y", "publish_at": now.isoformat(), "expire_at": (now - timedelta(hours=1)).isoformat()},
        format="json",
    )
    assert res.status_code == 400
    assert "expire_at" in res.data["fields"]


def test_standard_user_cannot_create(user_client):
    assert user_client.post("/api/v1/announcements", {"title": "x", "body": "y"}, format="json").status_code == 403


def test_dashboard_differs_by_role(admin_client, user_client, admin_user):
    _make(admin_user, title="خبر")
    admin = admin_client.get("/api/v1/reports/dashboard").data
    user = user_client.get("/api/v1/reports/dashboard").data
    assert admin["role"] == "admin" and "stats" in admin and "recent_activity" in admin
    assert user["role"] == "user" and "stats" not in user
    assert user["announcements"][0]["title"] == "خبر"
