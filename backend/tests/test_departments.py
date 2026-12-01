import pytest

from apps.departments.models import Department
from apps.departments.services import seed_default_departments

pytestmark = pytest.mark.django_db


def test_four_default_departments_and_seed_is_idempotent():
    assert set(Department.objects.values_list("name", flat=True)) == {"مالی", "انبار", "تعمیرات", "فروش"}
    Department.objects.get(code="sales").delete()
    assert seed_default_departments() == 0  # حذف مدیر محترم شمرده می‌شود
    assert Department.objects.count() == 3


def test_admin_sees_all_standard_user_sees_only_own(admin_client, user_client):
    assert len(admin_client.get("/api/v1/departments").data) == 4
    own = user_client.get("/api/v1/departments").data
    assert [d["code"] for d in own] == ["finance"]


def test_standard_user_cannot_open_other_department(user_client, sales):
    assert user_client.get(f"/api/v1/departments/{sales.id}").status_code == 404


def test_admin_creates_department_and_duplicate_rejected(admin_client):
    res = admin_client.post("/api/v1/departments", {"code": "support", "name": "پشتیبانی"}, format="json")
    assert res.status_code == 201
    dup = admin_client.post("/api/v1/departments", {"code": "support2", "name": "پشتیبانی"}, format="json")
    assert dup.status_code == 409


def test_standard_user_cannot_create_department(user_client):
    res = user_client.post("/api/v1/departments", {"code": "x", "name": "ایکس"}, format="json")
    assert res.status_code == 403


def test_set_members_and_activity(admin_client, admin_user, standard_user, sales):
    res = admin_client.put(
        f"/api/v1/departments/{sales.id}/members", {"user_ids": [standard_user.id, admin_user.id]}, format="json"
    )
    assert res.status_code == 204
    members = admin_client.get(f"/api/v1/departments/{sales.id}/members").data
    assert {m["username"] for m in members} == {"ali", "admin"}
    activity = admin_client.get(f"/api/v1/departments/{sales.id}/activity").data
    assert activity[0]["action"] == "department.members_set"
