"""Create a workspace (onboarding), switch between workspaces, join by invite."""
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core_project.middleware.workspace import SESSION_KEY
from scanner.api.common import fail, load_context
from scanner.models import Membership
from scanner.services import workspaces

ROLES = ["ADMIN", "DEVELOPER", "VIEWER"]


class InviteRow(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    role = serializers.ChoiceField(choices=ROLES, default="DEVELOPER")


class NewWorkspaceForm(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=80)
    invites = InviteRow(many=True, required=False, max_length=20)


class WorkspacesView(APIView):
    serializer_class = NewWorkspaceForm
    permission_classes = [IsAuthenticated]

    def get(self, request):
        memberships = load_context(request).memberships
        return Response({"items": [{"id": m.organization_id, "name": m.organization.name, "role": m.role,
                                    "active": m.organization_id == getattr(load_context(request).workspace, "id", None)}
                                   for m in memberships]})

    def post(self, request):
        form = NewWorkspaceForm(data=request.data)
        form.is_valid(raise_exception=True)
        if Membership.objects.filter(user=request.user, role="OWNER").count() >= 5:
            return fail("You already own 5 workspaces. Delete one to make another.", "limit_reached", 409)
        organization = workspaces.create_workspace(request.user, form.validated_data["name"].strip(), request)
        sent = []
        for row in form.validated_data.get("invites", []):
            if row["email"].lower() != request.user.email.lower():
                workspaces.invite(organization, row["email"], row["role"], request.user, request)
                sent.append(row["email"])
        request.session[SESSION_KEY] = organization.id
        return Response({"status": "success", "workspace": {"id": organization.id, "name": organization.name,
                                                            "slug": organization.slug, "role": "OWNER"},
                         "invited": sent}, status=201)


class SwitchWorkspaceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        wanted = request.data.get("id")
        if not any(str(m.organization_id) == str(wanted) for m in load_context(request).memberships):
            return fail("You're not a member of that workspace.", "not_member", 404)
        request.session[SESSION_KEY] = int(wanted)
        return Response({"status": "success"})


class AcceptInviteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        organization = workspaces.accept_invite(request.user, str(request.data.get("token", ""))[:200], request)
        if organization is None:
            return fail("This invite expired, was used, or was sent to a different email.", "invalid_invite")
        request.session[SESSION_KEY] = organization.id
        return Response({"status": "success", "workspace": organization.name})
