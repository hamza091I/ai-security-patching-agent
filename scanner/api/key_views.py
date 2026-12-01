"""Workspace API keys for CI pipelines. We only store a hash; the key is shown once."""
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.authentication import hash_key
from scanner.models import APIKey
from scanner.permissions import WorkspaceRole
from scanner.services import audit


class KeyForm(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=100, default="CI key")


def _new_key(workspace, name):
    raw = APIKey.generate_raw_key()
    key = APIKey.objects.create(organization=workspace, name=name, prefix=raw[:11], key_hash=hash_key(raw))
    return key, raw


def key_row(key):
    return {"prefix": key.prefix, "name": key.name, "revoked": bool(key.revoked_at),
            "created_at": iso(key.created_at), "last_used_at": iso(key.last_used_at)}


class KeysView(APIView):
    serializer_class = KeyForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"GET": "ADMIN", "POST": "ADMIN"}

    def get(self, request):
        keys = APIKey.objects.filter(organization=require_workspace(request)).defer("key_hash").order_by("-created_at")
        return Response(paginate(keys, request, key_row))

    def post(self, request):
        workspace = require_workspace(request)
        form = KeyForm(data=request.data)
        form.is_valid(raise_exception=True)
        key, raw = _new_key(workspace, form.validated_data["name"])
        audit.record(workspace, "api_key.created", request=request, prefix=key.prefix)
        return Response({"status": "success", "api_key": {**key_row(key), "token": raw,
                                                          "warning": "Copy this key now. You won't see it again."}}, status=201)


class KeyActionView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "ADMIN"}

    @transaction.atomic
    def post(self, request, prefix, action):
        if action not in ("revoke", "rotate"):
            return fail("Unknown action.", "not_found", 404)
        workspace = require_workspace(request)
        key = APIKey.objects.select_for_update().filter(organization=workspace, prefix=prefix, revoked_at__isnull=True).first()
        if not key:
            return fail("API key not found.", "not_found", 404)
        key.revoked_at = timezone.now()
        key.save(update_fields=["revoked_at"])
        if action == "revoke":
            audit.record(workspace, "api_key.revoked", request=request, prefix=prefix)
            return Response({"status": "success", "prefix": prefix, "revoked": True})
        new_key, raw = _new_key(workspace, key.name)
        audit.record(workspace, "api_key.rotated", request=request, old_prefix=prefix, new_prefix=new_key.prefix)
        return Response({"status": "success", "api_key": {**key_row(new_key), "token": raw}}, status=201)
