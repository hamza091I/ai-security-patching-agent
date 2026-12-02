"""Password reset, email verification, password change, data export, account delete."""
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.tokens import default_token_generator
from django.http import JsonResponse
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.auth_forms import ChangePasswordForm, ResetConfirmForm
from scanner.api.common import fail
from scanner.services import account_tokens, privacy


class EmailForm(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class PasswordResetRequestView(APIView):
    serializer_class = EmailForm
    permission_classes = [AllowAny]
    throttle_scope = "password_reset"

    def post(self, request):
        form = EmailForm(data=request.data)
        form.is_valid(raise_exception=True)
        user = get_user_model().objects.filter(email__iexact=form.validated_data["email"], is_active=True).first()
        if user and user.has_usable_password():
            account_tokens.send_password_reset(user)
        # Same answer either way, so nobody can test which emails have accounts.
        return Response({"status": "accepted", "message": "If that email has an account, a reset link is on its way."})


class PasswordResetConfirmView(APIView):
    serializer_class = ResetConfirmForm
    permission_classes = [AllowAny]
    throttle_scope = "password_reset"

    def post(self, request):
        form = ResetConfirmForm(data=request.data)
        form.is_valid(raise_exception=True)
        try:
            user = get_user_model().objects.get(pk=int(force_str(urlsafe_base64_decode(form.validated_data["uid"]))))
        except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
            user = None
        if user is None or not default_token_generator.check_token(user, form.validated_data["token"]):
            return fail("This reset link is invalid or has already been used. Ask for a new one.", "invalid_token")
        form.check_for(user)
        user.set_password(form.validated_data["password"])
        user.save(update_fields=["password"])  # also signs out every other session
        return Response({"status": "success"})


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]
    throttle_scope = "password_reset"

    def post(self, request):
        user = account_tokens.verify_email(str(request.data.get("token", ""))[:200])
        if user is None:
            return fail("This link expired or was already used. Sign in and send a new one.", "invalid_token")
        if request.user.is_authenticated and request.user.pk == user.pk:
            request.session["email_verified"] = True
        return Response({"status": "success", "verified": True})


class ResendVerificationView(APIView):
    """Send a fresh confirmation link to the signed-in person's email."""
    permission_classes = [IsAuthenticated]
    throttle_scope = "password_reset"

    def post(self, request):
        if account_tokens.is_verified(request.user):
            return Response({"status": "success", "already_verified": True})
        account_tokens.send_verification(request.user)
        return Response({"status": "success", "message": "We sent a new link. It can take a minute to arrive."})


class ChangePasswordView(APIView):
    serializer_class = ChangePasswordForm
    permission_classes = [IsAuthenticated]
    throttle_scope = "login"

    def post(self, request):
        form = ChangePasswordForm(data=request.data)
        form.is_valid(raise_exception=True)
        user = request.user
        if user.has_usable_password() and not user.check_password(form.validated_data["current_password"]):
            return fail("Your current password is wrong.", "wrong_password")
        form.check_for(user)
        user.set_password(form.validated_data["password"])
        user.save(update_fields=["password"])
        update_session_auth_hash(request, user)  # keep this session, sign out the others
        return Response({"status": "success"})


class MyDataView(APIView):
    """GET downloads everything we hold about you. DELETE removes your account."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        response = JsonResponse(privacy.export_my_data(request.user), json_dumps_params={"indent": 2})
        response["Content-Disposition"] = 'attachment; filename="tarmeem-my-data.json"'
        return response

    def delete(self, request):
        if request.user.has_usable_password() and not request.user.check_password(str(request.data.get("password", ""))):
            return fail("Type your password to confirm.", "wrong_password")
        blocked = privacy.blocking_workspaces(request.user)
        if blocked:
            return fail(f"Hand over ownership of {', '.join(blocked)} before deleting your account.", "owner_must_transfer", 409)
        privacy.delete_account(request.user)
        return Response({"status": "success"})
