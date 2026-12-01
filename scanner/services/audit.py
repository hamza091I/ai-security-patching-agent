"""Write an audit log entry: who did what, in which workspace, from where."""
from django.conf import settings

from scanner.models import AuditLog


def client_ip(request):
    if request is None:
        return None
    # Only trust proxy headers when we know a proxy (Cloudflare/nginx) set them.
    if settings.TRUST_PROXY_HEADERS:
        forwarded = request.headers.get("CF-Connecting-IP") or request.headers.get("X-Real-IP") or ""
        if forwarded.strip():
            return forwarded.strip()
    return request.META.get("REMOTE_ADDR")


def record(organization, action, request=None, actor=None, **metadata):
    if organization is None:
        return None
    user = actor or (getattr(request, "user", None) if request else None)
    return AuditLog.objects.create(
        organization=organization,
        actor=user if getattr(user, "is_authenticated", False) else None,
        action=action,
        request_id=getattr(request, "request_id", "")[:80] if request else "",
        ip_address=client_ip(request),
        metadata=metadata,
    )
