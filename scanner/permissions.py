"""Who may do what inside a workspace."""
from rest_framework.permissions import BasePermission

from scanner.models import APIKey

ROLE_RANK = {"VIEWER": 0, "DEVELOPER": 1, "ADMIN": 2, "OWNER": 3}
API_KEY_ROLE = "DEVELOPER"  # keys can scan and read, never manage the workspace


def role_of(request):
    if isinstance(getattr(request, "auth", None), APIKey):
        return API_KEY_ROLE
    from scanner.api.common import load_context
    membership = getattr(load_context(request), "membership", None)
    return membership.role if membership else None


def has_role(request, minimum):
    role = role_of(request)
    return role is not None and ROLE_RANK.get(role, -1) >= ROLE_RANK[minimum]


class WorkspaceRole(BasePermission):
    """Views set `required_roles = {"POST": "ADMIN"}`; unlisted methods are open to members."""
    message = "Your role in this workspace can't do that."

    def has_permission(self, request, view):
        needed = getattr(view, "required_roles", {}).get(request.method)
        return True if not needed else has_role(request, needed)
