"""Turn repository webhook events into scan jobs (one job per source file)."""
import logging

import requests
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from scanner.models import RepositoryEvent, ScanJob
from scanner.services.integrations import create_integration_project
from scanner.services.provider_clients import ProviderClient, ProviderError, extract_source_files, normalize_ref
from scanner.services.provider_oauth import OAuthError, refresh_integration_token
from scanner.services.token_crypto import decrypt_token

logger = logging.getLogger("tarmeem")


def provider_client_for(integration):
    try:
        refresh_integration_token(integration)
    except OAuthError as exc:
        raise ProviderError(str(exc)) from exc
    return ProviderClient(integration.provider, decrypt_token(integration.access_token_encrypted),
                          timeout=settings.PROVIDER_HTTP_TIMEOUT_SECONDS)


def enqueue_remote_scan(integration, ref=None, event=None):
    """Download a repository ref and create one durable ScanJob per file."""
    client = provider_client_for(integration)
    ref = normalize_ref(ref) or integration.default_branch
    archive = client.download_repository(integration.repository_url, ref)
    files = extract_source_files(archive, settings.REMOTE_SCAN_MAX_FILES, settings.REMOTE_SCAN_MAX_FILE_BYTES)
    if not integration.project_id:
        create_integration_project(integration, integration.connected_by)
    jobs = ScanJob.objects.bulk_create([
        ScanJob(organization=integration.organization, project=integration.project,
                requested_by=integration.connected_by, repository_event=event, filename=filename, ref=ref,
                commit_sha=event.commit_sha if event else "", engines=["ast", "bandit", "javascript", "extended"],
                source_code=source_code)
        for filename, source_code in files
    ])
    from scanner.tasks import run_scan_job
    transaction.on_commit(lambda: [run_scan_job.delay(job.id) for job in jobs])
    return jobs


def process_queued_events(limit=20):
    events = (RepositoryEvent.objects.filter(status="QUEUED").select_related("integration", "integration__project")
              .order_by("created_at")[:limit])
    processed = failed = 0
    for event in events:
        integration = event.integration
        event.attempts += 1
        try:
            if not decrypt_token(integration.access_token_encrypted):
                raise ProviderError("Integration has no provider access token.")
            with transaction.atomic():
                jobs = enqueue_remote_scan(integration, event.ref or integration.default_branch, event=event)
                event.status, event.scan_job_count = "PROCESSED", len(jobs)
                event.processed_at, event.last_error = timezone.now(), ""
                event.save(update_fields=["status", "scan_job_count", "processed_at", "last_error", "attempts"])
            processed += 1
        except (ProviderError, OSError, ValueError, requests.RequestException) as exc:
            event.status, event.last_error = "INVALID", f"{type(exc).__name__}: {exc}"[:1000]
            event.save(update_fields=["status", "last_error", "attempts"])
            logger.warning("repo_event_failed", extra={"event_id": event.id, "error": type(exc).__name__})
            failed += 1
    return processed, failed
