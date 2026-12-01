"""Django REST framework: auth, rate limits, errors, docs."""
from core_project.env import env_int

from .base import TESTING

REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "scanner.authentication.WorkspaceAPIKeyAuthentication",  # first, so bad keys get a 401
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    # Rates are stored in Redis, so they hold across every app instance.
    "DEFAULT_THROTTLE_RATES": {
        "anon": "120/minute",
        "user": "1200/minute",
        "login": "10/minute",
        "signup": "5/minute",
        "password_reset": "5/hour",
        "contact": "5/hour",
        "scan": "60/minute",
        "assistant": "30/minute",
        "rum": "60/minute",
        "two_factor": "10/minute",
    },
    "EXCEPTION_HANDLER": "scanner.api.errors.friendly_exception_handler",
    "DEFAULT_SCHEMA_CLASS": "scanner.api.schema.DocsSchema",
    "DEFAULT_VERSIONING_CLASS": None,
    # How many proxies (nginx, Cloudflare) sit in front, so rate limits use the real client IP.
    "NUM_PROXIES": env_int("NUM_PROXIES", 0) or None,
}
if TESTING:
    # Tests hammer endpoints on purpose; the throttle tests turn this back on.
    REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"] = []

SPECTACULAR_SETTINGS = {
    "TITLE": "Tarmeem API",
    "DESCRIPTION": "Scan code, review findings, and ship fixes. Use a workspace API key as `Authorization: Bearer sa_...`.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
    "SCHEMA_PATH_PREFIX": r"/api/v1",
    "COMPONENT_SPLIT_REQUEST": True,
}
