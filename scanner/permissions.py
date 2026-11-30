from rest_framework.permissions import BasePermission

from scanner.models import Membership


ROLE_RANK = {"VIEWER": 0, "DEVELOPER": 1, "ADMIN": 2, "OWNER": 3}


def workspace_membership(user, organization):
    if not user or not user.is_authenticated or not organization:
        return None
    return Membership.objects.filter(user=user, organization=organization).first()


def has_workspace_role(user, organization, minimum_role="DEVELOPER"):
    membership = workspace_membership(user, organization)
    return bool(membership and ROLE_RANK.get(membership.role, -1) >= ROLE_RANK[minimum_role])


class WorkspaceRolePermission(BasePermission):
    """Require the minimum role declared by the view for each HTTP method."""

    message = "Your workspace role does not allow this operation."

    def has_permission(self, request, view):
        required = getattr(view, "required_roles", {}).get(request.method)
        if not required:
            return True
        organization = getattr(view, "get_workspace", lambda _user: None)(request.user)
        return has_workspace_role(request.user, organization, required)
