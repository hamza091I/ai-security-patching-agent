"""Members of the current workspace: list, invite, change role, remove."""
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import Membership, TeamInvite
from scanner.permissions import WorkspaceRole, role_of
from scanner.services import audit, workspaces
from django.utils import timezone

ROLES = ["ADMIN", "DEVELOPER", "VIEWER"]


class InviteForm(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    role = serializers.ChoiceField(choices=ROLES, default="DEVELOPER")


class TeamView(APIView):
    serializer_class = InviteForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "ADMIN"}

    def get(self, request):
        workspace = require_workspace(request)
        members = (Membership.objects.filter(organization=workspace).select_related("user")
                   .only("id", "role", "joined_at", "user__id", "user__email", "user__first_name", "user__last_name")
                   .order_by("joined_at"))
        page = paginate(members, request, lambda m: {
            "user_id": m.user_id, "email": m.user.email, "name": m.user.get_full_name(), "role": m.role,
            "joined_at": iso(m.joined_at)}, default=50)
        invites = TeamInvite.objects.filter(organization=workspace, accepted_at__isnull=True, expires_at__gt=timezone.now())
        page["pending_invites"] = [{"id": i.id, "email": i.email, "role": i.role, "expires_at": iso(i.expires_at)}
                                   for i in invites.only("id", "email", "role", "expires_at")[:50]]
        return Response(page)

    def post(self, request):
        workspace = require_workspace(request)
        form = InviteForm(data=request.data)
        form.is_valid(raise_exception=True)
        email = form.validated_data["email"].lower()
        if Membership.objects.filter(organization=workspace, user__email__iexact=email).exists():
            return fail("That person is already in this workspace.", "already_member", 409)
        invite = workspaces.invite(workspace, email, form.validated_data["role"], request.user, request)
        return Response({"status": "success", "invite_id": invite.id, "email": email}, status=201)


class MemberView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"PATCH": "ADMIN", "DELETE": "ADMIN"}

    def _member(self, request, user_id):
        return Membership.objects.filter(organization=require_workspace(request), user_id=user_id).select_related("user").first()

    def patch(self, request, user_id):
        member = self._member(request, user_id)
        role = str(request.data.get("role", "")).upper()
        if not member or role not in ROLES:
            return fail("Pick a valid member and role.")
        if member.role == "OWNER":
            return fail("The owner's role can't be changed.", "owner_locked", 409)
        if role == "ADMIN" and role_of(request) != "OWNER":
            return fail("Only the owner can make admins.", "owner_only", 403)
        member.role = role
        member.save(update_fields=["role"])
        audit.record(member.organization, "team.role_changed", request=request, user_id=user_id, role=role)
        return Response({"status": "success"})

    def delete(self, request, user_id):
        member = self._member(request, user_id)
        if not member:
            return fail("Member not found.", "not_found", 404)
        if member.role == "OWNER":
            return fail("The owner can't be removed.", "owner_locked", 409)
        member.delete()
        audit.record(member.organization, "team.member_removed", request=request, user_id=user_id)
        return Response({"status": "success"})
