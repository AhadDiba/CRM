from rest_framework import serializers

from .models import Message


class MessageSerializer(serializers.ModelSerializer):
    sender = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ["id", "conversation_id", "sender", "body", "created_at"]

    def get_sender(self, obj):
        return {"id": obj.sender_id, "full_name": obj.sender.full_name}


class ConversationSerializer(serializers.Serializer):
    """داده فهرست گفتگو. انتظار دارد از services.conversations_for آمده باشد."""

    id = serializers.IntegerField()
    kind = serializers.CharField()
    title = serializers.SerializerMethodField()
    other_user = serializers.SerializerMethodField()
    member_count = serializers.IntegerField()
    unread = serializers.IntegerField()
    last_message = serializers.SerializerMethodField()
    last_message_at = serializers.DateTimeField(allow_null=True)
    can_manage = serializers.SerializerMethodField()

    def _other(self, obj):
        if obj.kind != "direct":
            return None
        me = self.context["request"].user.pk
        for link in obj.member_links.all():
            if link.user_id != me:
                return link.user
        return None

    def get_title(self, obj):
        if obj.kind == "room":
            return obj.title
        other = self._other(obj)
        return other.full_name if other else "گفتگوی خصوصی"

    def get_other_user(self, obj):
        other = self._other(obj)
        return {"id": other.pk, "full_name": other.full_name, "is_active": other.is_active} if other else None

    def get_last_message(self, obj):
        if not obj.last_message_body:
            return None
        return {"body": obj.last_message_body[:120], "sender_id": obj.last_message_sender_id}

    def get_can_manage(self, obj):
        return obj.kind == "room" and self.context.get("can_manage", False)
