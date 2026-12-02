"""Sign in, sign up, sign out, and the "who am I" endpoint the web app calls first."""
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.auth_forms import LoginForm, SignupForm
from scanner.api.common import fail, load_context
from scanner.services import audit, sso, workspaces
from scanner.services.account_tokens import is_verified, mark_verified, send_verification
from scanner.services.audit import client_ip
from scanner.services.captcha import captcha_enabled, captcha_passed
from scanner.models import TwoFactorDevice

LOCK_AFTER = 8          # failed attempts per email before a 15 minute lock
CAPTCHA_AFTER = 3       # failed attempts before we ask for a captcha
PENDING_2FA = "pending_2fa"


def _fail_key(email):
    return f"login-fail:{email.lower()}"


def session_payload(request):
    user = request.user
    if not user.is_authenticated:
        return {"authenticated": False, "sso": sso.enabled_providers(), "captcha_site_key": settings.TURNSTILE_SITE_KEY or None}
    membership = request.membership
    device = TwoFactorDevice.objects.filter(user=user).only("confirmed_at").first()
    return {
        "authenticated": True,
        "user": {"id": user.id, "email": user.email, "name": user.get_full_name() or user.email.split("@")[0],
                 "two_factor": bool(device and device.is_on), "has_password": user.has_usable_password(),
                 "email_verified": request.session.get("email_verified") or is_verified(user)},
        "workspace": {"id": membership.organization_id, "name": membership.organization.name,
                      "slug": membership.organization.slug, "plan": membership.organization.plan,
                      "role": membership.role} if membership else None,
        "workspaces": [{"id": m.organization_id, "name": m.organization.name, "role": m.role} for m in request.memberships],
        "needs_onboarding": membership is None,
        "captcha_site_key": settings.TURNSTILE_SITE_KEY or None,
    }


@method_decorator(ensure_csrf_cookie, name="dispatch")
class SessionView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(session_payload(load_context(request)))


class LoginView(APIView):
    serializer_class = LoginForm
    permission_classes = [AllowAny]
    throttle_scope = "login"

    def post(self, request):
        form = LoginForm(data=request.data)
        form.is_valid(raise_exception=True)
        email, password = form.validated_data["email"].strip().lower(), form.validated_data["password"]
        failures = cache.get(_fail_key(email), 0)
        if failures >= LOCK_AFTER:
            return fail("Too many attempts. Please wait 15 minutes or reset your password.", "locked", 429)
        if failures >= CAPTCHA_AFTER and captcha_enabled() and not captcha_passed(form.validated_data.get("captcha"), client_ip(request)):
            return fail("Please complete the captcha.", "captcha_required", 400, captcha_required=True)
        account = get_user_model().objects.filter(email__iexact=email).only("username").first()
        user = authenticate(request, username=account.username if account else email, password=password)
        if user is None:
            cache.set(_fail_key(email), failures + 1, 900)
            return fail("That email and password don't match.", "invalid_credentials", 400,
                        captcha_required=captcha_enabled() and failures + 1 >= CAPTCHA_AFTER)
        cache.delete(_fail_key(email))
        device = TwoFactorDevice.objects.filter(user=user, confirmed_at__isnull=False).first()
        if device:
            request.session[PENDING_2FA] = {"user_id": user.id, "at": timezone.now().timestamp()}
            return Response({"status": "two_factor_required", "two_factor_required": True})
        login(request, user)
        for membership in user.organization_memberships.select_related("organization")[:5]:
            audit.record(membership.organization, "auth.login", request=request, actor=user)
        return Response({"status": "success", "welcome_name": user.first_name or user.email.split("@")[0]})


class SignupView(APIView):
    serializer_class = SignupForm
    permission_classes = [AllowAny]
    throttle_scope = "signup"

    def post(self, request):
        form = SignupForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        if not captcha_passed(data.get("captcha"), client_ip(request)):
            return fail("Please complete the captcha.", "captcha_required", 400, captcha_required=True)
        first, _, last = data["name"].strip().partition(" ")
        try:
            with transaction.atomic():
                user = get_user_model().objects.create_user(username=data["email"][:150], email=data["email"],
                                                            password=data["password"], first_name=first[:150], last_name=last[:150])
                joined = workspaces.accept_invite(user, data.get("invite"), request) if data.get("invite") else None
        except IntegrityError:
            return fail("An account with this email already exists. Try signing in.", "email_taken", 409)
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        if joined:
            mark_verified(user)  # the invite link already went to this inbox
            request.session["email_verified"] = True
        else:
            send_verification(user)
        return Response({"status": "success", "needs_onboarding": joined is None, "email_verified": joined is not None,
                         "workspace": joined.name if joined else None}, status=201)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"status": "success"})
