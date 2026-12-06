from urllib.parse import urlsplit

from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .realtime import user_group


class SameOriginMiddleware:
    """فقط اتصال از همان آدرسی که صفحه از آن باز شده پذیرفته می‌شود.

    ALLOWED_HOSTS در حالت بدون دامنه «*» است، پس بررسی Origin جداگانه لازم است تا سایت دیگری
    نتواند با کوکی کاربر به WebSocket وصل شود و پیام‌ها را بخواند.
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        headers = dict(scope.get("headers", []))
        origin = headers.get(b"origin", b"").decode("latin1")
        host = headers.get(b"host", b"").decode("latin1")
        if not origin or not host or urlsplit(origin).netloc != host:
            await send({"type": "websocket.close", "code": 4403})
            return
        return await self.inner(scope, receive, send)


class EventsConsumer(AsyncJsonWebsocketConsumer):
    """کانال رویدادهای لحظه‌ای هر کاربر (پیام جدید، تغییر گفتگو). ارسال پیام از REST انجام می‌شود."""

    async def connect(self):
        user = self.scope.get("user")
        if user is None or not user.is_authenticated or not user.is_active:
            await self.close(code=4401)
            return
        self.group = user_group(user.pk)
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        if content.get("type") == "ping":
            await self.send_json({"type": "pong"})

    async def push(self, event):
        await self.send_json(event["payload"])
