"""Small helpers every endpoint uses: workspace lookup, pagination, errors."""
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from scanner.models import APIKey

MAX_PAGE_SIZE = 100


def load_context(request):
    """Fill request.membership/workspace if middleware didn't (e.g. token auth in tests)."""
    raw = getattr(request, "_request", request)
    if getattr(raw, "_workspace_loaded", False) or getattr(raw, "membership", None) is not None:
        return raw
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated:
        from core_project.middleware.workspace import load_memberships, pick_active
        raw.memberships = load_memberships(user)
        raw.membership = pick_active(raw.memberships, raw.session.get("active_workspace_id") if hasattr(raw, "session") else None)
        raw.workspace = raw.membership.organization if raw.membership else None
    raw._workspace_loaded = True
    return raw


def workspace_of(request):
    """The workspace this request acts in (session user or API key)."""
    if isinstance(getattr(request, "auth", None), APIKey):
        return request.auth.organization
    return getattr(load_context(request), "workspace", None)


def require_workspace(request):
    workspace = workspace_of(request)
    if workspace is None:
        raise PermissionDenied("Create or join a workspace first.")
    return workspace


def fail(message, code="bad_request", http_status=status.HTTP_400_BAD_REQUEST, **extra):
    return Response({"status": "error", "code": code, "message": message, **extra}, status=http_status)


def page_numbers(request, default=20):
    try:
        number = max(1, int(request.query_params.get("page", 1)))
        size = max(1, min(MAX_PAGE_SIZE, int(request.query_params.get("page_size", default))))
    except (TypeError, ValueError):
        number, size = 1, default
    return number, size


def paginate(queryset, request, to_dict, default=20, count_from=None):
    """Return one page. Counts with a cheap COUNT(*) and fetches only `size` rows.

    `count_from` lets a view count on a lighter queryset (without display-only joins).
    """
    number, size = page_numbers(request, default)
    total = (count_from if count_from is not None else queryset).count()
    rows = queryset[(number - 1) * size: number * size]
    return {"page": number, "page_size": size, "total": total, "pages": (total + size - 1) // size,
            "has_next": number * size < total, "items": [to_dict(row) for row in rows]}


def iso(value):
    return value.isoformat() if value else None
