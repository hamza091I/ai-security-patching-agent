import logging

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from scanner.models import AuditLog, ScanJob
from scanner.services.publish import publish_event
from scanner.services.scan_runner import run_scan, save_scan


logger = logging.getLogger("tarmeem")


def _audit(job, action, metadata=None):
    AuditLog.objects.create(
        organization=job.organization,
        actor=job.requested_by,
        action=action,
        metadata={"job_id": job.id, **(metadata or {})},
    )


def recover_stale_jobs(stale_after_seconds=None):
    """Move abandoned RUNNING jobs back to PENDING or FAILED.

    A job is only requeued while it still has retry budget. This makes worker
    crashes recoverable without allowing an infinite retry loop.
    """
    stale_after = stale_after_seconds or settings.SCAN_JOB_STALE_SECONDS
    cutoff = timezone.now() - timezone.timedelta(seconds=stale_after)
    recovered = 0
    for job in ScanJob.objects.select_related("organization", "requested_by").filter(
        status="RUNNING", heartbeat_at__lt=cutoff
    ):
        if job.retry_count < job.max_retries:
            job.retry_count += 1
            job.status = "PENDING"
            job.progress = 0
            job.error_message = "Worker heartbeat expired; job returned to the queue."
            job.started_at = None
            job.heartbeat_at = None
            job.save(update_fields=["retry_count", "status", "progress", "error_message", "started_at", "heartbeat_at"])
            _audit(job, "scan_job.recovered", {"retry_count": job.retry_count})
        else:
            job.status = "FAILED"
            job.error_message = "Worker heartbeat expired and retry budget was exhausted."
            job.completed_at = timezone.now()
            job.save(update_fields=["status", "error_message", "completed_at"])
            _audit(job, "scan_job.failed", {"reason": "stale_job_retry_exhausted"})
        recovered += 1
    return recovered


def requeue_failed_jobs(limit=10):
    """Requeue failed jobs that still have retry budget."""
    jobs = ScanJob.objects.filter(status="FAILED", retry_count__lt=settings.SCAN_JOB_MAX_RETRIES).order_by("created_at")[:max(1, min(limit, 100))]
    count = 0
    for job in jobs:
        job.status = "PENDING"
        job.progress = 0
        job.error_message = "Queued for retry by worker policy."
        job.completed_at = None
        job.heartbeat_at = None
        job.max_retries = settings.SCAN_JOB_MAX_RETRIES
        job.save(update_fields=["status", "progress", "error_message", "completed_at", "heartbeat_at", "max_retries"])
        _audit(job, "scan_job.retry_queued", {"retry_count": job.retry_count})
        count += 1
    return count


def execute_scan_job(job_id):
    """Run one durable job and enforce a post-execution timeout guard."""
    with transaction.atomic():
        # of=("self",) locks only the job row; Postgres refuses to lock outer-joined rows.
        job = ScanJob.objects.select_for_update(of=("self",)).select_related("organization", "project", "requested_by").get(pk=job_id)
        if job.status != "PENDING":
            return job
        now = timezone.now()
        job.status = "RUNNING"
        job.progress = 10
        job.started_at = now
        job.heartbeat_at = now
        job.timeout_seconds = job.timeout_seconds or settings.SCAN_JOB_TIMEOUT_SECONDS
        job.save(update_fields=["status", "progress", "started_at", "heartbeat_at", "timeout_seconds"])

    
    try:
        outcome = run_scan(job.source_code, job.filename, job.engines or None)
        if outcome["duration_ms"] / 1000 > job.timeout_seconds:
            raise TimeoutError(f"Scan took longer than {job.timeout_seconds}s.")
        if outcome["syntax_error"]:
            raise ValueError(outcome["syntax_error"].get("message", "The file has a syntax error."))
        scan = save_scan(user=job.requested_by, organization=job.organization, project=job.project,
                         filename=job.filename, code=job.source_code, outcome=outcome)
        payload = {
            "scan_id": scan.id, "language": outcome["language"], "is_vulnerable": bool(outcome["findings"]),
            "findings_count": len(outcome["findings"]), "vulnerabilities": outcome["findings"],
            "engines": outcome["engines"], "patched_code": outcome["patch"]["patched_code"], "patch": outcome["patch"],
            "summary": outcome["summary"], "duration_seconds": round(outcome["duration_ms"] / 1000, 3),
        }
        ScanJob.objects.filter(pk=job_id).update(status="SUCCEEDED", progress=100, result=payload,
                                                 completed_at=timezone.now(), heartbeat_at=timezone.now())
        _audit(job, "scan_job.succeeded", {"scan_id": scan.id, "finding_count": len(outcome["findings"])})
    except Exception as exc:
        # Users see a short reason; the full error goes to our logs only.
        logger.exception("scan_job_failed", extra={"job_id": job_id})
        reason = str(exc)[:300] if isinstance(exc, (ValueError, TimeoutError)) else "The scan failed unexpectedly."
        ScanJob.objects.filter(pk=job_id).update(status="FAILED", progress=100, error_message=reason,
                                                 completed_at=timezone.now(), heartbeat_at=timezone.now())
        _audit(job, "scan_job.failed", {"error_type": type(exc).__name__})

    job = ScanJob.objects.get(pk=job_id)
    if job.repository_event_id:
        # Best effort: a provider outage must never lose a finished scan. The
        # publish worker retries events whose feedback could not be delivered.
        try:
            publish_event(job.repository_event)
        except Exception:  # pragma: no cover - defensive, provider network boundary
            logger.exception("repository_event_publish_failed", extra={"job_id": job.id})
    return job
