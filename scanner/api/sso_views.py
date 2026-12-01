"""Browser redirects for "Sign in with GitHub / Google"."""
from django.contrib.auth import login
from django.shortcuts import redirect
from django.utils.http import urlencode
from django.views import View

from scanner.models import TwoFactorDevice
from scanner.api.auth_views import PENDING_2FA
from scanner.services import sso


class SSOStartView(View):
    def get(self, request, provider):
        if provider not in sso.enabled_providers():
            return redirect("/login?" + urlencode({"error": "That sign-in option isn't set up yet."}))
        return redirect(sso.start(provider, request.session))


class SSOCallbackView(View):
    def get(self, request, provider):
        if provider not in sso.PROVIDERS or request.GET.get("error"):
            return redirect("/login?" + urlencode({"error": "Sign-in was cancelled."}))
        try:
            user, _created = sso.finish(provider, request.session, request.GET.get("state", ""), request.GET.get("code", ""))
        except sso.SSOError as exc:
            return redirect("/login?" + urlencode({"error": str(exc)}))
        if TwoFactorDevice.objects.filter(user=user, confirmed_at__isnull=False).exists():
            from django.utils import timezone
            request.session[PENDING_2FA] = {"user_id": user.id, "at": timezone.now().timestamp()}
            return redirect("/login?step=2fa")
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return redirect("/welcome")
