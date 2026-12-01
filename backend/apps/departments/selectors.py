from django.db.models import Count, Q, QuerySet

from apps.accounts.access import get_grants

from .models import Department


def departments_visible_to(user) -> QuerySet[Department]:
    """دپارتمان‌هایی که کاربر اجازه دیدنشان را دارد.

    - دارنده department.manage سراسری (مدیر کل): همه دپارتمان‌ها، فعال و غیرفعال.
    - بقیه: دپارتمان‌های فعالی که عضو آن‌اند، به‌علاوه دپارتمان‌هایی که نقش دامنه‌دار در آن دارند.
    مجوز department.view سراسری برای کاربر عادی یعنی «دپارتمان‌های خودم»، نه همه.
    """
    grants = get_grants(user)
    qs = Department.objects.annotate(
        member_count=Count("member_links", filter=Q(member_links__user__is_active=True), distinct=True)
    )
    if grants.has("department.manage"):
        return qs
    if not grants.has_any_scope("department.view"):
        return qs.none()
    scoped = grants.departments_for("department.view") or set()
    visible_ids = Department.objects.filter(
        Q(member_links__user=user) | Q(pk__in=scoped), is_active=True
    ).values("pk")
    return qs.filter(pk__in=visible_ids)


def can_view_department(user, department_id: int) -> bool:
    return departments_visible_to(user).filter(pk=department_id).exists()
