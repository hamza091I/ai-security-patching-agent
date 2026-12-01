"""Work out which workspace the signed-in user is acting in.

Also tells Postgres which workspaces this request may see, so row level
security policies act as a second lock behind the normal query filters.
"""
from django.conf import settings
from django.db import connection

from scanner.models import Membership

SESSION_KEY = "active_workspace_id"


def load_memberships(user):
    return list(
        Membership.objects.filter(user=user)
        .select_related("organization")
        .only("id", "role", "organization_id", "organization__id", "organization__name",
              "organization__slug", "organization__plan", "joined_at")
        .order_by("joined_at")
    )


def pick_active(memberships, wanted_id):
    for membership in memberships:
        if membership.organization_id == wanted_id:
            return membership
    return memberships[0] if memberships else None


def set_tenant_scope(org_ids):
    if not settings.ROW_LEVEL_SECURITY:
        return
    with connection.cursor() as cursor:
        cursor.execute("SELECT set_config('app.org_ids', %s, false)", [",".join(str(i) for i in org_ids)])


class WorkspaceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.workspace = None
        request.membership = None
        request.memberships = []
        scoped = False
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            request.memberships = load_memberships(user)
            request.membership = pick_active(request.memberships, request.session.get(SESSION_KEY))
            request.workspace = request.membership.organization if request.membership else None
            if request.memberships:
                set_tenant_scope(m.organization_id for m in request.memberships)
                scoped = True
        try:
            return self.get_response(request)
        finally:
            if scoped:
                # Connections are reused, so always clear the scope afterwards.
                set_tenant_scope([])
