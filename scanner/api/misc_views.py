"""Audit log, report downloads, the public contact form, and browser performance beacons."""
import csv
import json
import logging

from django.http import StreamingHttpResponse
from rest_framework import serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import AuditLog, ContactMessage, VulnerabilityReport
from scanner.permissions import WorkspaceRole
from scanner.services import audit, emails
from scanner.services.captcha import captcha_passed

logger = logging.getLogger("tarmeem")


class AuditLogView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"GET": "ADMIN"}

    def get(self, request):
        logs = (AuditLog.objects.filter(organization=require_workspace(request)).select_related("actor")
                .only("id", "action", "metadata", "ip_address", "created_at", "actor__email").order_by("-created_at"))
        action = request.query_params.get("action", "").strip()[:60]
        if action:
            logs = logs.filter(action__startswith=action)
        return Response(paginate(logs, request, lambda log: {
            "id": log.id, "action": log.action, "actor": getattr(log.actor, "email", None) or "system",
            "metadata": log.metadata, "ip": log.ip_address, "at": iso(log.created_at)}, default=50))


class _Echo:
    def write(self, value):
        return value


class ReportExportView(APIView):
    """CSV / JSON / SARIF download. Rows stream out, so big exports don't fill memory."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        workspace = require_workspace(request)
        rows = (VulnerabilityReport.objects.filter(organization=workspace).order_by("id")
                .values_list("id", "scan_id", "cwe_id", "engine", "severity", "status", "line_number", "description", "recommendation"))
        kind = request.query_params.get("type", "csv").lower()
        audit.record(workspace, "report.exported", request=request, format=kind)
        names = ["id", "scan_id", "cwe_id", "engine", "severity", "status", "line", "description", "recommendation"]
        if kind == "csv":
            writer = csv.writer(_Echo())
            body = (writer.writerow(row) for row in [names, *rows.iterator(chunk_size=500)])
            response = StreamingHttpResponse(body, content_type="text/csv")
            response["Content-Disposition"] = 'attachment; filename="tarmeem-findings.csv"'
            return response
        if kind == "sarif":
            results = [{"ruleId": r[2], "level": {"CRITICAL": "error", "HIGH": "error", "MEDIUM": "warning"}.get(r[4], "note"),
                        "message": {"text": r[7]}, "locations": [{"physicalLocation": {
                            "artifactLocation": {"uri": f"scan/{r[1]}"}, "region": {"startLine": r[6] or 1}}}]}
                       for r in rows.iterator(chunk_size=500)]
            sarif = {"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
                     "runs": [{"tool": {"driver": {"name": "Tarmeem"}}, "results": results}]}
            response = StreamingHttpResponse([json.dumps(sarif)], content_type="application/sarif+json")
            response["Content-Disposition"] = 'attachment; filename="tarmeem-findings.sarif"'
            return response
        return Response({"findings": [dict(zip(names, row)) for row in rows[:5000]]})


class ContactForm(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=120)
    email = serializers.EmailField(max_length=254)
    company = serializers.CharField(max_length=120, required=False, allow_blank=True)
    topic = serializers.ChoiceField(choices=["sales", "support", "security", "partnership", "other"])
    message = serializers.CharField(min_length=10, max_length=4000)
    website = serializers.CharField(required=False, allow_blank=True, max_length=200)  # honeypot: humans leave it empty
    captcha = serializers.CharField(required=False, allow_blank=True, max_length=2048)


class ContactView(APIView):
    serializer_class = ContactForm
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "contact"

    def post(self, request):
        form = ContactForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        if data.get("website"):
            return Response({"status": "success"})  # quietly drop bots
        if not captcha_passed(data.get("captcha"), audit.client_ip(request)):
            return fail("Please complete the captcha.", "captcha_required", captcha_required=True)
        message = ContactMessage.objects.create(name=data["name"], email=data["email"], company=data.get("company", ""),
                                                topic=data["topic"], message=data["message"], ip_address=audit.client_ip(request))
        emails.send_contact_message(message)
        return Response({"status": "success", "message": "Thanks! We usually reply within one business day."}, status=201)


class RumForm(serializers.Serializer):
    name = serializers.ChoiceField(choices=["LCP", "INP", "CLS", "FCP", "TTFB", "JS_ERROR"])
    value = serializers.FloatField(min_value=0, max_value=600000)
    page = serializers.CharField(max_length=200)
    rating = serializers.CharField(max_length=20, required=False, allow_blank=True)
    detail = serializers.CharField(max_length=500, required=False, allow_blank=True)


class RumView(APIView):
    """Real user monitoring: the browser reports Core Web Vitals and JS errors here."""
    serializer_class = RumForm
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "rum"

    def post(self, request):
        form = RumForm(data=request.data)
        if form.is_valid():
            logger.info("rum", extra={f"rum_{k}": v for k, v in form.validated_data.items()})
        return Response(status=204)
