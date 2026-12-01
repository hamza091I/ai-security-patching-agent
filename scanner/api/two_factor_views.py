"""Turn on/off an authenticator app, and finish a sign-in that needs a code."""
from django.contrib.auth import get_user_model, login
from django.utils import timezone
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.auth_forms import TwoFactorForm
from scanner.api.auth_views import PENDING_2FA
from scanner.api.common import fail
from scanner.models import TwoFactorDevice
from scanner.services import totp
from scanner.services.token_crypto import decrypt_token, encrypt_token

PENDING_SECONDS = 300


def code_is_valid(device, code):
    """Accept a fresh authenticator code, or burn one backup code."""
    step = totp.matching_step(decrypt_token(device.secret_encrypted), code)
    if step is not None and step > device.last_used_step:
        TwoFactorDevice.objects.filter(pk=device.pk).update(last_used_step=step)
        return True
    hashed = totp.hash_backup_code(code or "")
    if hashed in device.backup_code_hashes:
        device.backup_code_hashes = [h for h in device.backup_code_hashes if h != hashed]
        device.save(update_fields=["backup_code_hashes"])
        return True
    return False


class TwoFactorLoginView(APIView):
    serializer_class = TwoFactorForm
    permission_classes = [AllowAny]
    throttle_scope = "two_factor"

    def post(self, request):
        pending = request.session.get(PENDING_2FA)
        if not pending or timezone.now().timestamp() - pending["at"] > PENDING_SECONDS:
            return fail("Your sign-in timed out. Please enter your password again.", "expired")
        form = TwoFactorForm(data=request.data)
        form.is_valid(raise_exception=True)
        user = get_user_model().objects.get(pk=pending["user_id"])
        device = TwoFactorDevice.objects.filter(user=user, confirmed_at__isnull=False).first()
        if not device or not code_is_valid(device, form.validated_data["code"]):
            return fail("That code didn't work. Codes change every 30 seconds.", "invalid_code")
        request.session.pop(PENDING_2FA, None)
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return Response({"status": "success", "welcome_name": user.first_name or user.email.split("@")[0]})


class TwoFactorSetupView(APIView):
    """GET starts setup (new secret + QR). POST confirms with a code and returns backup codes."""
    serializer_class = TwoFactorForm
    permission_classes = [IsAuthenticated]
    throttle_scope = "two_factor"

    def get(self, request):
        device = TwoFactorDevice.objects.filter(user=request.user).first()
        if device and device.is_on:
            return fail("Two-factor is already on.", "already_on", 409)
        secret = totp.new_secret()
        TwoFactorDevice.objects.update_or_create(user=request.user, defaults={
            "secret_encrypted": encrypt_token(secret), "confirmed_at": None, "backup_code_hashes": [], "last_used_step": 0})
        link = totp.setup_link(secret, request.user.email)
        return Response({"secret": secret, "qr": totp.qr_svg(link)})

    def post(self, request):
        form = TwoFactorForm(data=request.data)
        form.is_valid(raise_exception=True)
        device = TwoFactorDevice.objects.filter(user=request.user, confirmed_at__isnull=True).first()
        if not device or totp.matching_step(decrypt_token(device.secret_encrypted), form.validated_data["code"]) is None:
            return fail("That code didn't match. Check your phone's clock and try again.", "invalid_code")
        codes, hashes = totp.new_backup_codes()
        device.confirmed_at, device.backup_code_hashes = timezone.now(), hashes
        device.save(update_fields=["confirmed_at", "backup_code_hashes"])
        return Response({"status": "success", "backup_codes": codes})


class TwoFactorDisableView(APIView):
    serializer_class = TwoFactorForm
    permission_classes = [IsAuthenticated]
    throttle_scope = "two_factor"

    def post(self, request):
        device = TwoFactorDevice.objects.filter(user=request.user, confirmed_at__isnull=False).first()
        if not device:
            return fail("Two-factor is already off.", "already_off")
        if not code_is_valid(device, str(request.data.get("code", ""))):
            return fail("Enter a current code from your authenticator app.", "invalid_code")
        device.delete()
        return Response({"status": "success"})
