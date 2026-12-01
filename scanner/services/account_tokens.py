"""Email-verification and password-reset links."""
import hashlib
import secrets

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from scanner.models import EmailVerification
from scanner.services import emails


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def send_verification(user):
    if not user.email:
        return
    raw = secrets.token_urlsafe(32)
    EmailVerification.objects.update_or_create(user=user, defaults={
        "token_hash": _hash(raw), "expires_at": timezone.now() + timezone.timedelta(hours=48), "verified_at": None})
    emails.send_verify_email(user.email, f"{settings.PUBLIC_BASE_URL}/verify-email?token={raw}")


def verify_email(raw):
    item = EmailVerification.objects.filter(token_hash=_hash(raw or ""), verified_at__isnull=True).first()
    if not item or item.expired():
        return False
    item.verified_at = timezone.now()
    item.save(update_fields=["verified_at"])
    return True


def send_password_reset(user):
    """Django's token dies as soon as the password changes, so each link works once."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    emails.send_password_reset(user.email, f"{settings.PUBLIC_BASE_URL}/reset-password?uid={uid}&token={token}")
