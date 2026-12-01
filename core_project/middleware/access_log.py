"""One JSON log line per request, and a warning when a request is slow."""
import logging
import time

from django.conf import settings

logger = logging.getLogger("tarmeem")


class AccessLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.perf_counter()
        response = self.get_response(request)
        took_ms = round((time.perf_counter() - started) * 1000, 1)
        fields = {
            "request_id": getattr(request, "request_id", ""),
            "method": request.method,
            "path": request.path,
            "status": response.status_code,
            "duration_ms": took_ms,
            "user_id": getattr(getattr(request, "user", None), "id", None),
            "workspace_id": getattr(getattr(request, "workspace", None), "id", None),
        }
        if took_ms >= settings.SLOW_REQUEST_MS:
            logger.warning("slow_request", extra=fields)
        elif not request.path.startswith(("/static/", "/health")):
            logger.info("request", extra=fields)
        response["Server-Timing"] = f"app;dur={took_ms}"
        return response
