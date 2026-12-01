"""`Authorization: Bearer sa_...` workspace API keys. Only a hash of each key is stored."""
import hashlib
import hmac

from django.utils import timezone
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from scanner.models import APIKey


def hash_key(raw_key):
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


class WorkspaceAPIKeyAuthentication(BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        header = request.headers.get("Authorization", "")
        if not header:
            return None
        keyword, _, raw_key = header.partition(" ")
        if keyword.lower() != "bearer" or not raw_key.startswith("sa_") or len(raw_key) > 100:
            raise AuthenticationFailed("Use a Bearer workspace API key.")
        key = APIKey.objects.select_related("organization__owner").filter(prefix=raw_key[:11], revoked_at__isnull=True).first()
        if not key or not hmac.compare_digest(key.key_hash, hash_key(raw_key)):
            raise AuthenticationFailed("Invalid or revoked API key.")
        if not key.last_used_at or (timezone.now() - key.last_used_at).total_seconds() > 60:
            APIKey.objects.filter(pk=key.pk).update(last_used_at=timezone.now())  # at most once a minute
        return key.organization.owner, key

    def authenticate_header(self, request):
        return self.keyword
