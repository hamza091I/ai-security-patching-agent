"""Turn every error into a short, friendly JSON answer. Details go to our logs only."""
import logging

from django.http import JsonResponse
from rest_framework import exceptions, status
from rest_framework.views import exception_handler

logger = logging.getLogger("tarmeem")

FRIENDLY = {
    exceptions.NotAuthenticated: "Please sign in first.",
    exceptions.AuthenticationFailed: "Your sign-in didn't work. Please sign in again.",
    exceptions.PermissionDenied: "Your role in this workspace can't do that.",
    exceptions.NotFound: "We couldn't find that.",
    exceptions.MethodNotAllowed: "That action isn't supported here.",
    exceptions.UnsupportedMediaType: "Send the request as JSON.",
    exceptions.ParseError: "The request body isn't valid JSON.",
}


def _first_message(detail):
    if isinstance(detail, list):
        return _first_message(detail[0]) if detail else "Please check your input."
    if isinstance(detail, dict):
        for value in detail.values():
            return _first_message(value)
    return str(detail)


def friendly_exception_handler(exc, context):
    request = context.get("request")
    request_id = getattr(request, "request_id", "")
    response = exception_handler(exc, context)
    if response is None:
        logger.exception("unhandled_api_error", extra={"request_id": request_id, "path": getattr(request, "path", "")})
        return JsonResponse({"status": "error", "code": "server_error", "request_id": request_id,
                             "message": "Something broke on our side. We've logged it; please try again."}, status=500)
    if isinstance(exc, exceptions.Throttled):
        wait = int(exc.wait or 60)
        message = f"Too many tries. Please wait {wait} seconds."
    elif isinstance(exc, exceptions.ValidationError):
        message = _first_message(exc.detail)
    else:
        message = next((text for kind, text in FRIENDLY.items() if isinstance(exc, kind)), _first_message(response.data))
    fields = exc.detail if isinstance(exc, exceptions.ValidationError) and isinstance(exc.detail, dict) else None
    response.data = {"status": "error", "code": getattr(exc, "default_code", "error"), "message": message, "request_id": request_id}
    if fields:
        response.data["fields"] = {key: _first_message(value) for key, value in fields.items()}
    if response.status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
        logger.error("api_error", extra={"request_id": request_id, "status": response.status_code})
    return response
