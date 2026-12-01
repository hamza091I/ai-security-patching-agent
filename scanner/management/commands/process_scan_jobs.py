"""Run queued scan jobs without Celery (handy for local debugging)."""
import time

from django.core.management.base import BaseCommand

from scanner.models import ScanJob
from scanner.services.publish import publish_pending_events
from scanner.services.scan_jobs import execute_scan_job, recover_stale_jobs, requeue_failed_jobs


class Command(BaseCommand):
    help = "Recover and process scan jobs; use --loop to keep polling."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)
        parser.add_argument("--retry-failed", action="store_true")
        parser.add_argument("--recover-stale", action="store_true")
        parser.add_argument("--stale-after", type=int, default=None)
        parser.add_argument("--no-publish", action="store_true")
        parser.add_argument("--loop", action="store_true")
        parser.add_argument("--poll-interval", type=float, default=5.0)

    def handle(self, *args, **options):
        limit = max(1, min(options["limit"], 100))
        while True:
            if options["recover_stale"]:
                recover_stale_jobs(options["stale_after"])
            if options["retry_failed"]:
                requeue_failed_jobs(limit)
            job_ids = list(ScanJob.objects.filter(status="PENDING").order_by("created_at").values_list("id", flat=True)[:limit])
            for job_id in job_ids:
                job = execute_scan_job(job_id)
                self.stdout.write(f"job={job.id} status={job.status}")
            self.stdout.write(f"Processed {len(job_ids)} scan job(s).")
            if not options["no_publish"]:
                publish_pending_events(limit=limit)
            if not options["loop"]:
                return
            time.sleep(max(1.0, options["poll_interval"]))
