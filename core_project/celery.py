"""Background worker setup. Run with: celery -A core_project worker -B"""
import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core_project.settings")

app = Celery("tarmeem")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks(["scanner"])

app.conf.beat_schedule = {
    "rescue-stuck-scans": {"task": "scanner.tasks.rescue_stuck_scans", "schedule": 120.0},
    "retry-failed-scans": {"task": "scanner.tasks.retry_failed_scans", "schedule": 300.0},
    "process-repo-events": {"task": "scanner.tasks.process_repo_events", "schedule": 30.0},
    "publish-repo-results": {"task": "scanner.tasks.publish_repo_results", "schedule": 60.0},
    "delete-old-scans": {"task": "scanner.tasks.delete_old_scans", "schedule": crontab(hour=3, minute=17)},
}
