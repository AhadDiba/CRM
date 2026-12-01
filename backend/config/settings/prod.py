from .base import *  # noqa: F401,F403
from .env import env_bool

DEBUG = False
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 180 if env_bool("ENABLE_HSTS", True) else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
