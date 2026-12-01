from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.access import require, require_global
from apps.audit.models import AuditLog
from apps.audit.services import ACTION_LABELS_FA

from . import services
from .selectors import departments_visible_to


class DepartmentSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    code = serializers.SlugField(max_length=50)
    name = serializers.CharField(max_length=100)
    description = serializers.CharField(allow_blank=True, required=False, default="")
    is_active = serializers.BooleanField(required=False, default=True)
    sort_order = serializers.IntegerField(min_value=0, required=False, default=0)
    member_count = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)


class MembersSerializer(serializers.Serializer):
    user_ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=True)


class DepartmentListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated(), require("department.view")()]
        return [IsAuthenticated(), require_global("department.manage")()]

    def get(self, request):
        return Response(DepartmentSerializer(departments_visible_to(request.user), many=True).data)

    def post(self, request):
        ser = DepartmentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = {k: v for k, v in ser.validated_data.items() if k != "is_active"}
        dept = services.create_department(actor=request.user, request=request._request, **data)
        return Response(
            DepartmentSerializer(departments_visible_to(request.user).get(pk=dept.pk)).data,
            status=status.HTTP_201_CREATED,
        )


class DepartmentDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated(), require("department.view")()]
        return [IsAuthenticated(), require_global("department.manage")()]

    def get(self, request, pk):
        dept = get_object_or_404(departments_visible_to(request.user), pk=pk)
        return Response(DepartmentSerializer(dept).data)

    def patch(self, request, pk):
        dept = get_object_or_404(departments_visible_to(request.user), pk=pk)
        ser = DepartmentSerializer(data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        services.update_department(actor=request.user, request=request._request, department=dept, data=ser.validated_data)
        return Response(DepartmentSerializer(departments_visible_to(request.user).get(pk=pk)).data)


class DepartmentMembersView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated(), require("department.view")()]
        return [IsAuthenticated(), require_global("department.manage")()]

    def get(self, request, pk):
        dept = get_object_or_404(departments_visible_to(request.user), pk=pk)
        members = dept.members.filter(is_active=True).order_by("first_name", "last_name")
        return Response(
            [{"id": u.id, "username": u.username, "full_name": u.full_name} for u in members]
        )

    def put(self, request, pk):
        dept = get_object_or_404(departments_visible_to(request.user), pk=pk)
        ser = MembersSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        services.set_members(
            actor=request.user, request=request._request, department=dept, user_ids=ser.validated_data["user_ids"]
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class DepartmentActivityView(APIView):
    """فعالیت‌های اخیر دپارتمان: رویدادهای خود دپارتمان و تسک‌های آن."""

    permission_classes = [IsAuthenticated, require("department.view")]

    def get(self, request, pk):
        dept = get_object_or_404(departments_visible_to(request.user), pk=pk)
        logs = (
            AuditLog.objects.select_related("actor")
            .filter(
                Q(target_type="departments.department", target_id=str(dept.pk))
                | Q(target_type="tasks.task", metadata__department_id=dept.pk)
            )[:20]
        )
        return Response(
            [
                {
                    "id": log.id,
                    "action": log.action,
                    "action_label": ACTION_LABELS_FA.get(log.action, log.action),
                    "actor_name": log.actor.full_name if log.actor else log.actor_username,
                    "created_at": log.created_at,
                }
                for log in logs
            ]
        )
