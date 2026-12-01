from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.access import can, require_global
from apps.core.pagination import StandardPagination

from . import services
from .models import Announcement


class AnnouncementSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.full_name", read_only=True)
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = Announcement
        fields = [
            "id", "title", "body", "is_pinned", "publish_at", "expire_at",
            "author_id", "author_name", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["author_id", "created_at", "updated_at"]
        extra_kwargs = {"publish_at": {"required": False}, "expire_at": {"required": False, "allow_null": True}}

    def get_is_active(self, obj):
        now = timezone.now()
        return not obj.is_deleted and obj.publish_at <= now and (obj.expire_at is None or obj.expire_at > now)


class AnnouncementListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAuthenticated(), require_global("announcement.manage")()]

    def get(self, request):
        # کاربر عادی فقط اعلان‌های فعال را می‌بیند؛ مدیر با ?scope=all همه (به‌جز حذف‌شده‌ها) را
        manage = can(request.user, "announcement.manage")
        if manage and request.query_params.get("scope") == "all":
            qs = Announcement.objects.filter(is_deleted=False)
        else:
            qs = Announcement.objects.active()
        qs = qs.select_related("author")
        paginator = StandardPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(AnnouncementSerializer(page, many=True).data)

    def post(self, request):
        ser = AnnouncementSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ann = services.create_announcement(actor=request.user, request=request._request, **ser.validated_data)
        return Response(AnnouncementSerializer(ann).data, status=status.HTTP_201_CREATED)


class AnnouncementDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAuthenticated(), require_global("announcement.manage")()]

    def _get(self, request, pk):
        base = Announcement.objects.filter(is_deleted=False)
        if not can(request.user, "announcement.manage"):
            base = Announcement.objects.active()
        return get_object_or_404(base.select_related("author"), pk=pk)

    def get(self, request, pk):
        return Response(AnnouncementSerializer(self._get(request, pk)).data)

    def patch(self, request, pk):
        ann = self._get(request, pk)
        ser = AnnouncementSerializer(ann, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ann = services.update_announcement(
            actor=request.user, request=request._request, announcement=ann, data=ser.validated_data
        )
        return Response(AnnouncementSerializer(ann).data)

    def delete(self, request, pk):
        services.delete_announcement(actor=request.user, request=request._request, announcement=self._get(request, pk))
        return Response(status=status.HTTP_204_NO_CONTENT)


class AnnouncementPinView(APIView):
    permission_classes = [IsAuthenticated, require_global("announcement.manage")]

    def post(self, request, pk):
        ann = get_object_or_404(Announcement.objects.filter(is_deleted=False), pk=pk)
        pinned = bool(request.data.get("is_pinned", not ann.is_pinned))
        ann = services.update_announcement(
            actor=request.user, request=request._request, announcement=ann, data={"is_pinned": pinned}
        )
        return Response(AnnouncementSerializer(ann).data)
