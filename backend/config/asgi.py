"""نقطه ورود ASGI: HTTP با Django و WebSocket (/ws/) با Channels."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")

django_application = get_asgi_application()

from channels.auth import AuthMiddlewareStack  # noqa: E402 — باید بعد از راه‌اندازی Django import شود
from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402

from apps.chat.consumers import SameOriginMiddleware  # noqa: E402
from apps.chat.routing import websocket_urlpatterns  # noqa: E402

application = ProtocolTypeRouter(
    {
        "http": django_application,
        "websocket": SameOriginMiddleware(AuthMiddlewareStack(URLRouter(websocket_urlpatterns))),
    }
)
