"""Connect GitHub/GitLab repositories (OAuth) and list them."""
from datetime import timedelta

from django.conf import settings
from django.db.models import Count, OuterRef, Subquery
from django.shortcuts import redirect
from django.utils import timezone
from rest_framework import serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import RepositoryEvent, RepositoryIntegration
from scanner.permissions import WorkspaceRole
from scanner.services import audit
from scanner.services.integrations import create_integration_project, hash_secret
from scanner.services.provider_oauth import OAuthError, build_authorization_url, exchange_code, new_state
from scanner.services.safe_urls import check_repository_url


class IntegrationForm(serializers.Serializer):
    provider = serializers.ChoiceField(choices=["GITHUB", "GITLAB"])
    repository_url = serializers.URLField(max_length=300)
    default_branch = serializers.RegexField(r"^[\w./-]{1,120}$", required=False, default="main")
    webhook_secret = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def to_internal_value(self, data):
        data = {**data, "provider": str(data.get("provider", "")).upper()}
        return super().to_internal_value(data)

    def validate_repository_url(self, value):
        problem = check_repository_url(value)
        if problem:
            raise serializers.ValidationError(problem)
        return value.rstrip("/")


def integration_row(item):
    return {"id": item.id, "provider": item.provider, "status": item.status, "repository_url": item.repository_url,
            "default_branch": item.default_branch, "project_id": item.project_id,
            "oauth_status": "CONNECTED" if item.status == "ACTIVE" else "NOT_CONNECTED",
            "token_expires_at": iso(item.token_expires_at), "events_count": item.events_count,
            "last_event_status": item.last_event_status,
            "webhook_ready": bool(item.webhook_secret_hash or (item.provider == "GITHUB" and settings.GITHUB_WEBHOOK_SECRET)),
            "webhook_url": f"{settings.PUBLIC_BASE_URL}/api/v1/webhooks/{item.provider.lower()}/{item.id}/"}


class IntegrationsView(APIView):
    serializer_class = IntegrationForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "ADMIN"}

    def get(self, request):
        last_status = RepositoryEvent.objects.filter(integration=OuterRef("pk")).order_by("-created_at").values("status")[:1]
        items = (RepositoryIntegration.objects.filter(organization=require_workspace(request))
                 .defer("access_token_encrypted", "refresh_token_encrypted", "metadata")
                 .annotate(events_count=Count("events"), last_event_status=Subquery(last_status))
                 .order_by("provider", "repository_url"))
        return Response(paginate(items, request, integration_row))

    def post(self, request):
        workspace = require_workspace(request)
        form = IntegrationForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        secret = data.get("webhook_secret", "").strip()
        integration, created = RepositoryIntegration.objects.get_or_create(
            organization=workspace, provider=data["provider"], repository_url=data["repository_url"],
            defaults={"default_branch": data["default_branch"], "webhook_secret_hash": hash_secret(secret) if secret else "",
                      "connected_by": request.user})
        if not created:
            integration.default_branch = data["default_branch"]
            if secret:
                integration.webhook_secret_hash = hash_secret(secret)
            integration.save(update_fields=["webhook_secret_hash", "default_branch", "updated_at"])
        project = create_integration_project(integration, request.user)
        audit.record(workspace, "integration.created", request=request, integration_id=integration.id, provider=data["provider"])
        return Response({"status": "success", "integration": {"id": integration.id, "provider": integration.provider,
                                                              "repository_url": integration.repository_url,
                                                              "project_id": project.id, "oauth_status": "NOT_CONNECTED"}},
                        status=201 if created else 200)


class OAuthStartView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"GET": "ADMIN"}

    def get(self, request, integration_id):
        integration = RepositoryIntegration.objects.filter(id=integration_id, organization=require_workspace(request)).first()
        if not integration:
            return fail("Integration not found.", "not_found", 404)
        integration.oauth_state, integration.oauth_state_created_at = new_state(), timezone.now()
        integration.save(update_fields=["oauth_state", "oauth_state_created_at", "updated_at"])
        try:
            url = build_authorization_url(integration.provider, integration.oauth_state)
        except (RuntimeError, ValueError):
            return fail("This provider isn't configured on the server yet.", "provider_not_configured", 503)
        return Response({"status": "success", "provider": integration.provider, "authorization_url": url})


class OAuthCallbackView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, provider):
        state, code = request.query_params.get("state", ""), request.query_params.get("code", "")
        if request.query_params.get("error"):
            return redirect("/app/integrations?result=denied")
        integration = RepositoryIntegration.objects.filter(provider=provider.upper(), oauth_state=state).first() if state else None
        fresh = bool(integration and integration.oauth_state_created_at
                     and integration.oauth_state_created_at >= timezone.now() - timedelta(minutes=10))
        if not fresh or not code:
            return redirect("/app/integrations?result=expired")
        try:
            values = exchange_code(provider, code, state)
        except (OAuthError, ValueError):
            return redirect("/app/integrations?result=failed")
        for field, value in values.items():
            setattr(integration, field, value)
        integration.status, integration.oauth_state, integration.oauth_state_created_at = "ACTIVE", "", None
        integration.save(update_fields=[*values.keys(), "status", "oauth_state", "oauth_state_created_at", "updated_at"])
        audit.record(integration.organization, "integration.oauth_connected", request=request, integration_id=integration.id)
        return redirect(f"/app/integrations?result=connected&id={integration.id}")
