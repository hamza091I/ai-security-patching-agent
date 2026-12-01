"""Dashboard numbers: workspace overview, per-engine stats, benchmark scores, usage."""
import json
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.db.models import Count, Max, Q, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import iso, require_workspace
from scanner.models import CodeScan, UsageRecord, VulnerabilityReport
from scanner.services import stats_cache
from scanner.services.engine_catalog import engines

OPEN = ["OPEN", "REOPENED", "IN_PROGRESS"]


def _overview(workspace):
    findings = VulnerabilityReport.objects.filter(organization=workspace, scan__deleted_at__isnull=True)
    # One query for all the counters instead of five.
    counts = findings.aggregate(
        open=Count("id", filter=Q(status__in=OPEN)),
        critical=Count("id", filter=Q(status__in=OPEN, severity="CRITICAL")),
        high=Count("id", filter=Q(status__in=OPEN, severity="HIGH")),
        medium=Count("id", filter=Q(status__in=OPEN, severity="MEDIUM")),
        low=Count("id", filter=Q(status__in=OPEN, severity="LOW")),
        resolved=Count("id", filter=Q(status="RESOLVED")),
    )
    scans = CodeScan.objects.filter(organization=workspace)
    since = timezone.now() - timedelta(days=13)
    trend = {row["day"]: row for row in scans.filter(created_at__gte=since).annotate(day=TruncDate("created_at"))
             .values("day").annotate(scans=Count("id"), vulnerable=Count("id", filter=Q(is_vulnerable=True)))}
    days = [(since + timedelta(days=i)).date() for i in range(14)]
    recent = (scans.only("id", "filename", "language", "is_vulnerable", "created_at")
              .annotate(finding_count=Count("vulnerabilities")).order_by("-created_at")[:6])
    return {
        "stats": {"open_findings": counts["open"], "critical_findings": counts["critical"],
                  "resolved_findings": counts["resolved"], "scans": scans.count(),
                  "projects": workspace.projects.count(), "members": workspace.memberships.count(),
                  "queued_jobs": workspace.scan_jobs.filter(status__in=["PENDING", "RUNNING"]).count()},
        "severity": {k: counts[k] for k in ("critical", "high", "medium", "low")},
        "trend": [{"day": d.isoformat(), "scans": trend.get(d, {}).get("scans", 0),
                   "vulnerable": trend.get(d, {}).get("vulnerable", 0)} for d in days],
        "recent_scans": [{"id": s.id, "filename": s.filename, "language": s.language, "is_vulnerable": s.is_vulnerable,
                          "finding_count": s.finding_count, "created_at": iso(s.created_at)} for s in recent],
    }


def _engine_stats(workspace):
    """Credit every engine that detected a finding, not just the first one. One aggregate query."""
    findings = VulnerabilityReport.objects.filter(organization=workspace)
    ids = [engine["id"] for engine in engines()]
    sums = {}
    for engine in ids:
        saw = Q(detected_by__contains=[engine]) | Q(engine=engine, detected_by=[])
        sums[f"{engine}__total"] = Count("id", filter=saw)
        sums[f"{engine}__open"] = Count("id", filter=saw & Q(status__in=OPEN))
        for level in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
            sums[f"{engine}__{level.lower()}"] = Count("id", filter=saw & Q(severity=level))
        sums[f"{engine}__last"] = Max("scan__created_at", filter=saw)
    numbers = findings.aggregate(**sums)
    top = findings.values("engine", "cwe_id", "vulnerability_type").annotate(n=Count("id")).order_by("engine", "-n")
    top_by_engine = {}
    for row in top:
        bucket = top_by_engine.setdefault(row["engine"], [])
        if len(bucket) < 3:
            bucket.append({"cwe_id": row["cwe_id"], "title": row["vulnerability_type"], "count": row["n"]})
    result = [{**engine, "findings": numbers[f"{engine['id']}__total"], "open": numbers[f"{engine['id']}__open"],
               "last_seen": iso(numbers[f"{engine['id']}__last"]),
               "severity": {k: numbers[f"{engine['id']}__{k}"] for k in ("critical", "high", "medium", "low")},
               "top_cwes": top_by_engine.get(engine["id"], [])} for engine in engines()]
    return {"engines": result, "total_rules": sum(e["rules"] for e in result)}


class OverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        workspace = require_workspace(request)
        data = stats_cache.cached(workspace.id, "overview", lambda: _overview(workspace), seconds=30)
        return Response({**data, "workspace": {"id": workspace.id, "name": workspace.name, "plan": workspace.plan}})


class EngineStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        workspace = require_workspace(request)
        return Response(stats_cache.cached(workspace.id, "engines", lambda: _engine_stats(workspace), seconds=60))


def _benchmark():
    reports = Path(settings.BASE_DIR) / "reports"
    for name in ("hamzeh-week1-merged-evaluation.json", "hamzeh-week1-evaluation.json"):
        try:
            report = json.loads((reports / name).read_text(encoding="utf-8"))
            return {"available": True, "source": name, "metrics": report.get("metrics", {}), "counts": report.get("counts", {}),
                    "total_cases": report.get("total_cases", report.get("metrics", {}).get("total", 0))}
        except (OSError, ValueError):
            continue
    return {"available": False}


class BenchmarkView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # The file only changes on deploy, so cache it for an hour.
        return Response(cache.get_or_set("benchmark-summary", _benchmark, 3600))


class UsageView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        workspace = require_workspace(request)
        since = timezone.localdate().replace(day=1)
        rows = (UsageRecord.objects.filter(organization=workspace, period__gte=since)
                .values("metric").annotate(total=Sum("quantity")))
        scans = CodeScan.objects.filter(organization=workspace, created_at__date__gte=since).count()
        return Response({"plan": workspace.plan, "period_start": since.isoformat(),
                         "usage": {"scans": scans, **{r["metric"]: r["total"] for r in rows}}})
