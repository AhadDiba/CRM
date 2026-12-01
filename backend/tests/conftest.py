import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Role, User, UserRole
from apps.accounts.rbac import STANDARD, SUPER_ADMIN
from apps.accounts.services import sync_rbac
from apps.departments.services import seed_default_departments

PASSWORD = "Str0ng-Passw0rd!"


@pytest.fixture(autouse=True)
def _rbac(db):
    sync_rbac()
    seed_default_departments()


@pytest.fixture(autouse=True)
def _clear_cache():
    from django.core.cache import cache

    cache.clear()
    yield
    cache.clear()


def make_user(username: str, role: str = STANDARD, departments=(), **extra) -> User:
    user = User.objects.create_user(
        username=username, password=PASSWORD, first_name=extra.pop("first_name", "نام"),
        last_name=extra.pop("last_name", "خانوادگی"), **extra,
    )
    UserRole.objects.create(user=user, role=Role.objects.get(code=role))
    for dept in departments:
        user.department_links.create(department=dept)
    return user


@pytest.fixture
def admin_user(db):
    return make_user("admin", SUPER_ADMIN, first_name="مدیر", last_name="کل")


@pytest.fixture
def finance(db):
    from apps.departments.models import Department

    return Department.objects.get(code="finance")


@pytest.fixture
def sales(db):
    from apps.departments.models import Department

    return Department.objects.get(code="sales")


@pytest.fixture
def standard_user(db, finance):
    return make_user("ali", departments=[finance], first_name="علی", last_name="رضایی")


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def admin_client(admin_user):
    c = APIClient()
    c.force_authenticate(admin_user)
    return c


@pytest.fixture
def user_client(standard_user):
    c = APIClient()
    c.force_authenticate(standard_user)
    return c
