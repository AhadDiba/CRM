"""داشبورد. در مرحله ۱ فقط داده‌های واقعی موجود (کاربر، دپارتمان، اعلان، رویداد) برگردانده می‌شود؛
شاخص‌های تسک در مرحله ۲ و پیام‌ها در مرحله ۳ اضافه می‌شوند."""

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.access import get_grants
from apps.accounts.models import User
from apps.announcements.models import Announcement
from apps.announcements.views import AnnouncementSerializer
from apps.audit.models import AuditLog
from apps.audit.views import AuditLogSerializer
from apps.departments.selectors import departments_visible_to
from apps.departments.views import DepartmentSerializer


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        grants = get_grants(request.user)
        announcements = Announcement.objects.active().select_related("author")[:5]
        data = {
            "role": "admin" if grants.is_super_admin else "user",
            "announcements": AnnouncementSerializer(announcements, many=True).data,
            "departments": DepartmentSerializer(departments_visible_to(request.user), many=True).data,
        }
        if grants.has("user.view"):
            data["stats"] = {
                "users_total": User.objects.count(),
                "users_active": User.objects.filter(is_active=True).count(),
                "departments_total": departments_visible_to(request.user).count(),
                "announcements_active": Announcement.objects.active().count(),
            }
        if grants.has("audit.view"):
            data["recent_activity"] = AuditLogSerializer(
                AuditLog.objects.select_related("actor")[:10], many=True
            ).data
        return Response(data)
