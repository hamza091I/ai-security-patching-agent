"""Signed-in people must confirm their email before using the app's API.

Account pages (sign in/out, confirm email, resend, password, my data) stay open
so people can finish confirming. Once confirmed we remember it in the session,
so this costs one small query per request only until the email is confirmed.
"""
from django.http import JsonResponse

from scanner.services.account_tokens import is_verified

SESSION_FLAG = "email_verified"
OPEN_PATHS = ("/api/v1/auth/", "/api/v1/me/", "/api/v1/contact/", "/api/v1/rum/")


class EmailVerifiedMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if (request.path.startswith("/api/v1/") and not request.path.startswith(OPEN_PATHS)
                and user is not None and user.is_authenticated and not request.session.get(SESSION_FLAG)):
            if not is_verified(user):
                return JsonResponse({"status": "error", "code": "email_not_verified",
                                     "message": "Confirm your email first. We sent a link to your inbox.",
                                     "request_id": getattr(request, "request_id", "")}, status=403)
            request.session[SESSION_FLAG] = True
        return self.get_response(request)
