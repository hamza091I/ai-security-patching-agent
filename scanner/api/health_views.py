"""Health checks for load balancers/uptime monitors, and Prometheus metrics."""
import hmac

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.db.models import Count
from django.http import HttpResponse, JsonResponse

from scanner.models import CodeScan, ScanJob, VulnerabilityReport


def health(request):
    """Liveness: the process is up. Cheap, no database."""
    return JsonResponse({"status": "ok", "service": "tarmeem"})


def ready(request):
    """Readiness: database, cache, and migrations are all fine."""
    checks = {}
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        checks["database"] = "ok"
        executor = MigrationExecutor(connection)
        checks["migrations"] = "ok" if not executor.migration_plan(executor.loader.graph.leaf_nodes()) else "pending"
    except Exception:
        checks["database"] = "down"
    try:
        cache.set("ready-probe", 1, 5)
        checks["cache"] = "ok" if cache.get("ready-probe") == 1 else "down"
    except Exception:
        checks["cache"] = "down"
    healthy = all(value == "ok" for value in checks.values())
    return JsonResponse({"status": "ready" if healthy else "not_ready", **checks}, status=200 if healthy else 503)


def metrics(request):
    """Prometheus text format. Protected by METRICS_TOKEN (Bearer)."""
    token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not settings.METRICS_TOKEN or not hmac.compare_digest(token, settings.METRICS_TOKEN):
        return JsonResponse({"detail": "Not allowed."}, status=403)
    jobs = {row["status"]: row["n"] for row in ScanJob.objects.values("status").annotate(n=Count("id"))}
    lines = [
        "# TYPE tarmeem_scans_total counter", f"tarmeem_scans_total {CodeScan.all_objects.count()}",
        "# TYPE tarmeem_open_findings gauge",
        f"tarmeem_open_findings {VulnerabilityReport.objects.filter(status__in=['OPEN', 'REOPENED']).count()}",
        "# TYPE tarmeem_scan_jobs gauge",
        *[f'tarmeem_scan_jobs{{status="{status}"}} {count}' for status, count in sorted(jobs.items())],
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; version=0.0.4")
