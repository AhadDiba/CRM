from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.accounts.access import require_global
from apps.core.pagination import StandardPagination

from .models import AuditLog
from .services import ACTION_LABELS_FA


class AuditLogSerializer(serializers.ModelSerializer):
    action_label = serializers.SerializerMethodField()
    actor_name = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = [
            "id", "action", "action_label", "actor_id", "actor_username", "actor_name",
            "target_type", "target_id", "ip", "metadata", "created_at",
        ]

    def get_action_label(self, obj):
        return ACTION_LABELS_FA.get(obj.action, obj.action)

    def get_actor_name(self, obj):
        return obj.actor.full_name if obj.actor_id and obj.actor else obj.actor_username


class AuditLogListView(APIView):
    permission_classes = [IsAuthenticated, require_global("audit.view")]

    def get(self, request):
        qs = AuditLog.objects.select_related("actor")
        params = request.query_params
        if params.get("action"):
            qs = qs.filter(action=params["action"])
        if params.get("actor"):
            qs = qs.filter(actor_id=params["actor"]) if params["actor"].isdigit() else qs.none()
        if params.get("target_type"):
            qs = qs.filter(target_type=params["target_type"])
        if params.get("target_id"):
            qs = qs.filter(target_id=params["target_id"])
        if params.get("from"):
            qs = qs.filter(created_at__gte=params["from"])
        if params.get("to"):
            qs = qs.filter(created_at__lte=params["to"])
        paginator = StandardPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(AuditLogSerializer(page, many=True).data)
