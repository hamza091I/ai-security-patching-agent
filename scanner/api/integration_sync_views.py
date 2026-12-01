"""Work with a connected repository: browse it, sync it, see webhook deliveries."""
from django.utils import timezone
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import RepositoryEvent, RepositoryIntegration
from scanner.permissions import WorkspaceRole
from scanner.services import audit
from scanner.services.integrations import ingest_webhook
from scanner.services.provider_clients import ProviderError, normalize_ref
from scanner.services.publish import publish_event
from scanner.services.repo_events import enqueue_remote_scan, provider_client_for


def _integration(request, integration_id, **extra):
    return RepositoryIntegration.objects.filter(id=integration_id, organization=require_workspace(request), **extra).first()


class RepositoriesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, integration_id):
        integration = _integration(request, integration_id)
        if not integration:
            return fail("Integration not found.", "not_found", 404)
        try:
            repos = provider_client_for(integration).list_repositories()
        except ProviderError as exc:
            return fail(str(exc), "provider_error", 502)
        return Response({"status": "success", "repositories": [r.__dict__ for r in repos]})


class BranchesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, integration_id):
        integration = _integration(request, integration_id)
        if not integration:
            return fail("Integration not found.", "not_found", 404)
        try:
            branches = provider_client_for(integration).list_branches(integration.repository_url)
        except ProviderError as exc:
            return fail(str(exc), "provider_error", 502)
        return Response({"status": "success", "branches": branches})


class SyncView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "DEVELOPER"}

    def post(self, request, integration_id):
        integration = _integration(request, integration_id, status="ACTIVE")
        if not integration:
            return fail("Connect this repository first.", "not_connected", 404)
        ref = normalize_ref(str(request.data.get("ref", "")).strip()[:255]) or integration.default_branch
        event = RepositoryEvent.objects.create(integration=integration, event_type="SYNC", ref=ref, attempts=1,
                                               commit_sha=str(request.data.get("commit_sha", ""))[:100],
                                               payload={"source": "manual_sync"})
        try:
            jobs = enqueue_remote_scan(integration, ref, event=event)
        except ProviderError as exc:
            event.status, event.last_error = "INVALID", str(exc)[:1000]
            event.save(update_fields=["status", "last_error"])
            return fail(str(exc), "provider_error", 502)
        event.status, event.scan_job_count, event.processed_at = "PROCESSED", len(jobs), timezone.now()
        event.save(update_fields=["status", "scan_job_count", "processed_at"])
        audit.record(integration.organization, "integration.sync_queued", request=request, integration_id=integration.id, job_count=len(jobs))
        return Response({"status": "accepted", "event_id": event.id, "job_ids": [j.id for j in jobs], "file_count": len(jobs)}, status=202)


def event_row(event):
    return {"id": event.id, "event_type": event.event_type, "status": event.status, "ref": event.ref,
            "commit_sha": event.commit_sha, "attempts": event.attempts, "publish_attempts": event.publish_attempts,
            "scan_job_count": event.scan_job_count, "last_error": event.last_error, "publish_result": event.publish_result,
            "created_at": iso(event.created_at), "processed_at": iso(event.processed_at), "published_at": iso(event.published_at)}


class EventsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, integration_id):
        integration = _integration(request, integration_id)
        if not integration:
            return fail("Integration not found.", "not_found", 404)
        return Response(paginate(integration.events.defer("payload").order_by("-created_at"), request, event_row))


class PublishEventView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "ADMIN"}

    def post(self, request, integration_id, event_id):
        integration = _integration(request, integration_id)
        event = RepositoryEvent.objects.filter(id=event_id, integration=integration).first() if integration else None
        if not event:
            return fail("Repository event not found.", "not_found", 404)
        result = publish_event(event, force=True)
        audit.record(integration.organization, "integration.publish_requested", request=request, event_id=event.id)
        return Response({"status": result.get("status"), "event_id": event.id, "result": result},
                        status=202 if result.get("status") in {"waiting", "retry"} else 200)


class WebhookView(APIView):
    """GitHub/GitLab call this. The signature is checked before anything is stored."""
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = []

    def post(self, request, provider, integration_id):
        integration = RepositoryIntegration.objects.filter(id=integration_id, provider=provider.upper(),
                                                           status__in=["PENDING", "ACTIVE"]).first()
        if not integration:
            return fail("Integration not found.", "not_found", 404)
        try:
            event = ingest_webhook(integration, request.headers, request.body)
        except PermissionError:
            return fail("Invalid webhook signature.", "bad_signature", 401)
        except (ValueError, UnicodeDecodeError):
            return fail("Invalid webhook JSON.", "bad_json")
        return Response({"status": "accepted", "event_id": event.id, "event_type": event.event_type}, status=202)
