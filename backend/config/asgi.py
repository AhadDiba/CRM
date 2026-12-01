"""نقطه ورود ASGI. در مرحله ۳، مسیر /ws/ با Django Channels به اینجا اضافه می‌شود."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")

application = get_asgi_application()
