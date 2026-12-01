from django.db import transaction

from apps.audit.services import Actions, log_action
from apps.core.errors import ConflictError, DomainError

from .models import Department, UserDepartment

DEFAULT_DEPARTMENTS = [
    ("finance", "مالی", 10),
    ("warehouse", "انبار", 20),
    ("repair", "تعمیرات", 30),
    ("sales", "فروش", 40),
]


@transaction.atomic
def seed_default_departments() -> int:
    """دپارتمان‌های پیش‌فرض را فقط روی نصب خالی می‌سازد؛ اگر مدیر بعداً دپارتمانی حذف یا تغییر دهد، دوباره ساخته نمی‌شود."""
    if Department.objects.exists():
        return 0
    Department.objects.bulk_create(
        [Department(code=code, name=name, sort_order=order) for code, name, order in DEFAULT_DEPARTMENTS]
    )
    return len(DEFAULT_DEPARTMENTS)


def _ensure_unique(code: str | None, name: str | None, exclude_id: int | None = None) -> None:
    qs = Department.objects.exclude(pk=exclude_id) if exclude_id else Department.objects.all()
    if code and qs.filter(code=code).exists():
        raise ConflictError("این کد قبلاً برای دپارتمان دیگری ثبت شده است.", fields={"code": ["کد تکراری است."]})
    if name and qs.filter(name=name).exists():
        raise ConflictError("دپارتمانی با این نام وجود دارد.", fields={"name": ["نام تکراری است."]})


@transaction.atomic
def create_department(*, actor, request, code: str, name: str, description: str = "", sort_order: int = 0) -> Department:
    _ensure_unique(code, name)
    dept = Department.objects.create(code=code, name=name, description=description, sort_order=sort_order)
    log_action(Actions.DEPARTMENT_CREATED, actor=actor, target=dept, request=request, name=name)
    return dept


@transaction.atomic
def update_department(*, actor, request, department: Department, data: dict) -> Department:
    dept = Department.objects.select_for_update().get(pk=department.pk)
    _ensure_unique(data.get("code"), data.get("name"), exclude_id=dept.pk)
    changes = {}
    for field in ("code", "name", "description", "sort_order", "is_active"):
        if field in data and data[field] != getattr(dept, field):
            changes[field] = [getattr(dept, field), data[field]]
            setattr(dept, field, data[field])
    if changes:
        dept.save()
        log_action(Actions.DEPARTMENT_UPDATED, actor=actor, target=dept, request=request, changes=changes)
    return dept


@transaction.atomic
def set_members(*, actor, request, department: Department, user_ids: list[int]) -> None:
    from apps.accounts.models import User

    ids = set(user_ids)
    if User.objects.filter(pk__in=ids).count() != len(ids):
        raise DomainError("یک یا چند کاربر انتخاب‌شده وجود ندارد.", fields={"user_ids": ["کاربر نامعتبر است."]})
    current = set(UserDepartment.objects.filter(department=department).values_list("user_id", flat=True))
    UserDepartment.objects.filter(department=department, user_id__in=current - ids).delete()
    UserDepartment.objects.bulk_create([UserDepartment(user_id=u, department=department) for u in ids - current])
    if current != ids:
        log_action(
            Actions.DEPARTMENT_MEMBERS_SET, actor=actor, target=department, request=request,
            added=sorted(ids - current), removed=sorted(current - ids),
        )
