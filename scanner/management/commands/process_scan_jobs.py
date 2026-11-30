import time

from django.conf import settings
from django.core.management.base import BaseCommand

from scanner.models import ScanJob
from scanner.services.scan_jobs import execute_scan_job, recover_stale_jobs, requeue_failed_jobs
from scanner.services.publish import publish_pending_events


class Command(BaseCommand):
    help = "Recover and process durable scan jobs; use --loop for a persistent worker."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)
        parser.add_argument("--retry-failed", action="store_true", help="Requeue failed jobs with remaining retry budget.")
        parser.add_argument("--recover-stale", action="store_true", help="Recover RUNNING jobs with an expired heartbeat.")
        parser.add_argument("--stale-after", type=int, default=None, help="Override stale heartbeat age in seconds.")
        parser.add_argument("--no-publish", action="store_true", help="Skip publishing repository feedback after the batch.")
        parser.add_argument("--loop", action="store_true", help="Keep polling until the process receives a termination signal.")
        parser.add_argument("--poll-interval", type=float, default=5.0, help="Seconds to wait between polling cycles.")

    def handle(self, *args, **options):
        limit = max(1, min(options["limit"], 100))
        interval = max(1.0, min(options["poll_interval"], 300.0))
        while True:
            self._run_batch(options, limit)
            if not options["loop"]:
                return
            time.sleep(interval)

    def _run_batch(self, options, limit):
        recovered = recover_stale_jobs(options["stale_after"]) if options["recover_stale"] else 0
        retried = requeue_failed_jobs(limit) if options["retry_failed"] else 0
        job_ids = list(
            ScanJob.objects.filter(status="PENDING")
            .order_by("created_at")
            .values_list("id", flat=True)[:limit]
        )
        self.stdout.write(
            f"recovered={recovered} retried={retried} timeout={settings.SCAN_JOB_TIMEOUT_SECONDS}s"
        )
        if not job_ids:
            self.stdout.write("No pending scan jobs.")
        else:
            for job_id in job_ids:
                job = execute_scan_job(job_id)
                self.stdout.write(f"job={job.id} status={job.status} progress={job.progress}% retries={job.retry_count}")
            self.stdout.write(self.style.SUCCESS(f"Processed {len(job_ids)} scan job(s)."))
        if not options["no_publish"]:
            published = publish_pending_events()
            self.stdout.write(
                f"published={published['published']} waiting={published['waiting']} retry={published['retry']}"
            )
