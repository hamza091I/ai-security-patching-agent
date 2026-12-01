"""The findings list (filter, search, page) and updating one finding."""
from django.db.models import Q
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import Membership, VulnerabilityReport
from scanner.permissions import WorkspaceRole
from scanner.services import audit, stats_cache

STATUSES = [choice for choice, _ in VulnerabilityReport.STATUS_CHOICES]
SEVERITIES = [choice for choice, _ in VulnerabilityReport.SEVERITY_CHOICES]
COLUMNS = ("id", "scan_id", "cwe_id", "vulnerability_type", "engine", "language", "severity", "status",
           "line_number", "description", "recommendation", "fix_snippet", "updated_at", "assigned_to__email",
           "scan__filename")


class FindingUpdate(serializers.Serializer):
    status = serializers.ChoiceField(choices=STATUSES, required=False)
    assigned_to = serializers.EmailField(required=False, allow_blank=True)


def finding_row(row):
    return {"id": row["id"], "scan_id": row["scan_id"], "file": row["scan__filename"], "cwe_id": row["cwe_id"],
            "type": row["vulnerability_type"], "engine": row["engine"], "language": row["language"],
            "severity": row["severity"], "status": row["status"], "line": row["line_number"],
            "description": row["description"], "recommendation": row["recommendation"], "fix": row["fix_snippet"],
            "assigned_to": row["assigned_to__email"], "updated_at": iso(row["updated_at"])}


class FindingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        findings = VulnerabilityReport.objects.filter(organization=require_workspace(request), scan__deleted_at__isnull=True)
        params = request.query_params
        if params.get("status", "").upper() in STATUSES:
            findings = findings.filter(status=params["status"].upper())
        if params.get("severity", "").upper() in SEVERITIES:
            findings = findings.filter(severity=params["severity"].upper())
        if params.get("engine"):
            findings = findings.filter(engine=params["engine"][:20])
        search = params.get("q", "").strip()[:100]
        if search:
            findings = findings.filter(Q(cwe_id__icontains=search) | Q(vulnerability_type__icontains=search)
                                       | Q(description__icontains=search) | Q(scan__filename__icontains=search))
        rows = findings.order_by("-updated_at", "-id").values(*COLUMNS)
        return Response(paginate(rows, request, finding_row, default=50, count_from=findings.order_by()))


class FindingView(APIView):
    serializer_class = FindingUpdate
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"PATCH": "DEVELOPER"}

    def patch(self, request, finding_id):
        workspace = require_workspace(request)
        finding = VulnerabilityReport.objects.filter(id=finding_id, organization=workspace).first()
        if not finding:
            return fail("Finding not found.", "not_found", 404)
        form = FindingUpdate(data=request.data)
        form.is_valid(raise_exception=True)
        changes = form.validated_data
        if "status" in changes:
            finding.status = changes["status"]
        if "assigned_to" in changes:
            email = changes["assigned_to"]
            member = Membership.objects.filter(organization=workspace, user__email__iexact=email).select_related("user").first() if email else None
            if email and not member:
                return fail("That person isn't in this workspace.", "not_member")
            finding.assigned_to = member.user if member else None
        finding.save(update_fields=["status", "assigned_to", "updated_at"])
        stats_cache.bump(workspace.id)
        audit.record(workspace, "finding.updated", request=request, finding_id=finding.id, status=finding.status)
        return Response({"status": "success", "id": finding.id, "finding_status": finding.status,
                         "assigned_to": finding.assigned_to.email if finding.assigned_to else None})
