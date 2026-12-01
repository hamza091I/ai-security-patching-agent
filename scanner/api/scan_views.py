"""Scan a file right now, see past scans, open or delete one."""
from django.conf import settings
from django.db import transaction
from django.db.models import Count
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import CodeScan, Project
from scanner.permissions import WorkspaceRole
from scanner.services import audit, idempotency
from scanner.services.advisory import ai_advisory, knowledge_matches
from scanner.services.scan_runner import ENGINES_FOR, run_scan, save_scan
from scanner.services.scan_input import check_scan_input
from scanner.tasks import alert_on_critical_findings


class ScanForm(serializers.Serializer):
    code = serializers.CharField(trim_whitespace=False, max_length=settings.MAX_SCAN_BYTES)
    filename = serializers.CharField(max_length=255, default="sample.py")
    engine = serializers.ChoiceField(choices=list(ENGINES_FOR), required=False)
    project_id = serializers.IntegerField(required=False, min_value=1)


class ScanView(APIView):
    serializer_class = ScanForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "DEVELOPER"}
    throttle_scope = "scan"

    def post(self, request):
        return idempotency.run_once(request, f"scan:{request.user.id}", lambda: self._scan(request))

    def _scan(self, request):
        workspace = require_workspace(request)
        form = ScanForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        problem = check_scan_input(data["code"], data["filename"], data.get("engine"))
        if problem:
            return fail(problem, "invalid_scan_input")
        project = None
        if data.get("project_id"):
            project = Project.objects.filter(id=data["project_id"], organization=workspace).first()
            if not project:
                return fail("That project isn't in this workspace.", "project_not_found", 404)
        outcome = run_scan(data["code"], data["filename"], ENGINES_FOR.get(data.get("engine")))
        if outcome["syntax_error"]:
            return fail(outcome["syntax_error"].get("message", "The file has a syntax error."), "syntax_error",
                        findings=outcome["findings"])
        scan = save_scan(user=request.user, organization=workspace, project=project, filename=data["filename"],
                         code=data["code"], outcome=outcome)
        audit.record(workspace, "scan.completed", request=request, scan_id=scan.id, finding_count=len(outcome["findings"]))
        if any(f.get("severity") == "critical" for f in outcome["findings"]):
            transaction.on_commit(lambda: alert_on_critical_findings.delay(scan.id))
        return Response({
            "status": "success", "scan_id": scan.id, "language": outcome["language"],
            "is_vulnerable": bool(outcome["findings"]), "vulnerabilities": outcome["findings"],
            "patched_code": outcome["patch"]["patched_code"], "patch": outcome["patch"],
            "engines": outcome["engine_hits"], "raw_engine_counts": outcome["engines"], "summary": outcome["summary"],
            "rag": knowledge_matches(outcome["findings"]),
            "llm_advisory": ai_advisory(data["code"], outcome, wanted=request.data.get("use_llm") is True),
            "project": {"id": project.id, "slug": project.slug} if project else None,
        })


def scan_row(scan):
    return {"id": scan.id, "filename": scan.filename, "language": scan.language, "status": scan.status,
            "is_vulnerable": scan.is_vulnerable, "finding_count": scan.finding_count,
            "duration_ms": scan.duration_ms, "project": scan.project.name if scan.project else None,
            "created_at": iso(scan.created_at)}


class HistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        workspace = require_workspace(request)
        # One query for the page: the finding count comes from a GROUP BY, not a query per row.
        scans = (CodeScan.objects.filter(organization=workspace).select_related("project")
                 .only("id", "filename", "language", "status", "is_vulnerable", "duration_ms", "created_at", "project__name")
                 .annotate(finding_count=Count("vulnerabilities")).order_by("-created_at"))
        return Response(paginate(scans, request, scan_row))


class ScanDetailView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"DELETE": "ADMIN"}

    def get(self, request, scan_id):
        scan = CodeScan.objects.filter(id=scan_id, organization=require_workspace(request)).first()
        if not scan:
            return fail("Scan not found.", "not_found", 404)
        findings = scan.vulnerabilities.order_by("line_number").values(
            "id", "cwe_id", "vulnerability_type", "engine", "rule_id", "severity", "line_number",
            "description", "recommendation", "fix_snippet", "status")
        return Response({"id": scan.id, "filename": scan.filename, "language": scan.language,
                         "created_at": iso(scan.created_at), "original_code": scan.original_code,
                         "patched_code": scan.patched_code, "findings": list(findings)})

    def delete(self, request, scan_id):
        workspace = require_workspace(request)
        scan = CodeScan.objects.filter(id=scan_id, organization=workspace).first()
        if not scan:
            return fail("Scan not found.", "not_found", 404)
        scan.soft_delete()
        audit.record(workspace, "scan.deleted", request=request, scan_id=scan_id)
        return Response({"status": "success"})
