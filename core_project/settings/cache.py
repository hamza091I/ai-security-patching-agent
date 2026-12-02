"""Redis for caching, rate limits and the job queue."""
from core_project.env import env, env_int

from .base import TESTING

REDIS_URL = env("REDIS_URL")

if REDIS_URL and not TESTING:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
            "KEY_PREFIX": "tarmeem",
            "TIMEOUT": 300,
            "OPTIONS": {"socket_connect_timeout": 2, "socket_timeout": 2},
        }
    }
else:
    # Fine for tests and a single dev process. Production must set REDIS_URL,
    # otherwise each app instance would keep its own rate limits.
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"

CELERY_BROKER_URL = env("CELERY_BROKER_URL", REDIS_URL)
CELERY_RESULT_BACKEND = None
# RUN_TASKS_INLINE=1 runs background jobs inside the web request (small hosts with no worker).
CELERY_TASK_ALWAYS_EAGER = not CELERY_BROKER_URL or TESTING or env("RUN_TASKS_INLINE") == "1"
CELERY_TASK_EAGER_PROPAGATES = False
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_TASK_SOFT_TIME_LIMIT = env_int("SCAN_JOB_TIMEOUT_SECONDS", 300)
CELERY_TASK_TIME_LIMIT = CELERY_TASK_SOFT_TIME_LIMIT + 30
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
