"""Background jobs. They run in the Celery worker (Redis queue).

In tests and in dev without Redis, CELERY_TASK_ALWAYS_EAGER runs them inline.
Network-facing tasks retry with exponential backoff (2s, 4s, 8s ... + jitter).
"""
import logging
import smtplib

from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone

logger = logging.getLogger("tarmeem")


@shared_task(bind=True, autoretry_for=(smtplib.SMTPException, OSError), retry_backoff=2,
             retry_backoff_max=300, retry_jitter=True, max_retries=5)
def send_email_task(self, subject, body, to, reply_to=None):
    EmailMessage(subject=subject, body=body, to=to, reply_to=[reply_to] if reply_to else None).send()
    if subject.startswith("[Contact]") and reply_to:
        from scanner.models import ContactMessage
        ContactMessage.objects.filter(email=reply_to, emailed_at__isnull=True).update(emailed_at=timezone.now())


@shared_task(acks_late=True)
def run_scan_job(job_id):
    from scanner.services.scan_jobs import execute_scan_job
    return execute_scan_job(job_id).status


@shared_task
def rescue_stuck_scans():
    from scanner.services.scan_jobs import recover_stale_jobs
    return recover_stale_jobs()


@shared_task
def retry_failed_scans():
    from scanner.models import ScanJob
    from scanner.services.scan_jobs import requeue_failed_jobs
    count = requeue_failed_jobs()
    for job_id in ScanJob.objects.filter(status="PENDING").values_list("id", flat=True)[:50]:
        run_scan_job.delay(job_id)
    return count


@shared_task
def process_repo_events():
    from scanner.services.repo_events import process_queued_events
    return process_queued_events()


@shared_task
def publish_repo_results():
    from scanner.services.publish import publish_pending_events
    return publish_pending_events()


@shared_task
def delete_old_scans():
    """Privacy: scans hold customer source code, so we don't keep it forever."""
    from scanner.models import CodeScan
    cutoff = timezone.now() - timezone.timedelta(days=settings.SCAN_RETENTION_DAYS)
    deleted, _ = CodeScan.all_objects.filter(created_at__lt=cutoff).delete()
    logger.info("old_scans_deleted", extra={"count": deleted})
    return deleted


@shared_task
def alert_on_critical_findings(scan_id):
    from scanner.models import CodeScan, Membership
    from scanner.services.emails import send_critical_alert
    scan = CodeScan.objects.select_related("organization").filter(id=scan_id).first()
    if not scan or not scan.organization:
        return 0
    count = scan.vulnerabilities.filter(severity="CRITICAL").count()
    if count:
        admins = Membership.objects.filter(organization=scan.organization, role__in=["OWNER", "ADMIN"]).values_list("user__email", flat=True)
        emails = [email for email in admins if email]
        if emails:
            send_critical_alert(emails, scan.organization.name, count, f"{settings.PUBLIC_BASE_URL}/app/findings?severity=CRITICAL")
    return count
