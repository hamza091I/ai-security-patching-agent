"""Server-side checks for the sign-in and sign-up forms."""
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


class LoginForm(serializers.Serializer):
    email = serializers.CharField(max_length=254, trim_whitespace=True)
    password = serializers.CharField(max_length=256, trim_whitespace=False)
    captcha = serializers.CharField(max_length=2048, required=False, allow_blank=True)


class TwoFactorForm(serializers.Serializer):
    code = serializers.CharField(max_length=20)


class SignupForm(serializers.Serializer):
    name = serializers.CharField(max_length=120, min_length=2)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(max_length=256, trim_whitespace=False)
    invite = serializers.CharField(max_length=200, required=False, allow_blank=True)
    captcha = serializers.CharField(max_length=2048, required=False, allow_blank=True)

    def validate_email(self, value):
        value = value.strip().lower()
        if get_user_model().objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists. Try signing in.")
        return value

    def validate(self, data):
        first, _, last = data["name"].strip().partition(" ")
        probe = get_user_model()(username=data["email"], email=data["email"], first_name=first, last_name=last)
        try:
            password_validation.validate_password(data["password"], probe)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})
        return data


class NewPasswordForm(serializers.Serializer):
    password = serializers.CharField(max_length=256, trim_whitespace=False)

    def check_for(self, user):
        try:
            password_validation.validate_password(self.validated_data["password"], user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})


class ResetConfirmForm(NewPasswordForm):
    uid = serializers.CharField(max_length=64)
    token = serializers.CharField(max_length=128)


class ChangePasswordForm(NewPasswordForm):
    current_password = serializers.CharField(max_length=256, trim_whitespace=False)
