"""Remediation review: a person approves or rejects every suggested fix.

Nothing is ever applied automatically. Approving re-runs the scanner on the
patched code (a regression check) and records who decided.
"""
from django.http import StreamingHttpResponse
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import BaseRenderer, JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import AssistantRequest, CodeScan, VulnerabilityReport
from scanner.patching.patcher import propose_patch, validate_patch
from scanner.permissions import WorkspaceRole
from scanner.services import audit, idempotency
from scanner.services.explain import explain_finding


class DraftForm(serializers.Serializer):
    code = serializers.CharField(trim_whitespace=False, max_length=1_000_000)
    filename = serializers.CharField(max_length=255, default="sample.py")
    prompt = serializers.CharField(max_length=500, required=False, default="Suggest a safe fix")
    scan_id = serializers.IntegerField(required=False, min_value=1)


class DecisionForm(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["APPROVE", "REJECT"])
    note = serializers.CharField(max_length=500, required=False, allow_blank=True)


def review_row(item):
    return {"id": item.id, "status": item.status, "filename": (item.evidence or {}).get("filename"),
            "prompt": item.prompt, "proposed_patch": item.proposed_diff,
            "original_code": (item.evidence or {}).get("original_code", ""),
            "changes": (item.evidence or {}).get("changes", []), "regression_status": item.regression_status,
            "regression_result": item.regression_result, "requested_by": getattr(item.requested_by, "email", None),
            "decided_by": getattr(item.approved_by, "email", None), "created_at": iso(item.created_at),
            "updated_at": iso(item.updated_at)}


class ReviewQueueView(APIView):
    serializer_class = DraftForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "DEVELOPER"}
    throttle_scope = "assistant"

    def get(self, request):
        items = (AssistantRequest.objects.filter(organization=require_workspace(request))
                 .select_related("requested_by", "approved_by").order_by("-created_at"))
        status_filter = request.query_params.get("status", "").upper()
        if status_filter in {"DRAFT", "APPROVED", "REJECTED"}:
            items = items.filter(status=status_filter)
        return Response(paginate(items, request, review_row))

    def post(self, request):
        return idempotency.run_once(request, f"review:{request.user.id}", lambda: self._draft(request))

    def _draft(self, request):
        workspace = require_workspace(request)
        form = DraftForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        scan = CodeScan.objects.filter(id=data["scan_id"], organization=workspace).first() if data.get("scan_id") else None
        patch = propose_patch(data["code"], data["filename"])
        item = AssistantRequest.objects.create(
            organization=workspace, requested_by=request.user, scan=scan, prompt=data["prompt"],
            proposed_diff=patch["patched_code"],
            evidence={"filename": data["filename"], "original_code": data["code"], "changes": patch["changes"],
                      "validation": patch["validation"]})
        audit.record(workspace, "review.drafted", request=request, review_id=item.id)
        return Response({**review_row(item), "requires_human_approval": True, "auto_apply": False,
                         "request_id": item.id, "approval_decision": "PENDING"}, status=201)


class ReviewDecisionView(APIView):
    serializer_class = DecisionForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"PATCH": "ADMIN"}

    def patch(self, request, request_id):
        workspace = require_workspace(request)
        item = AssistantRequest.objects.filter(id=request_id, organization=workspace).first()
        if not item:
            return fail("Review not found.", "not_found", 404)
        if item.status != "DRAFT":
            return fail(f"This fix was already {item.status.lower()}.", "already_decided", 409)
        form = DecisionForm(data=request.data)
        form.is_valid(raise_exception=True)
        if form.validated_data["decision"] == "APPROVE":
            evidence = item.evidence or {}
            result = validate_patch(evidence.get("original_code", ""), item.proposed_diff, evidence.get("filename", "sample.py"))
            item.regression_result = result
            item.regression_passed = bool(result.get("syntax") and result.get("rescan"))
            item.regression_status = "PASSED" if item.regression_passed else "FAILED"
            item.status = "APPROVED"
        else:
            item.status, item.regression_passed, item.regression_status = "REJECTED", None, "NOT_RUN"
            item.regression_result = {"status": "not_run", "reason": form.validated_data.get("note") or "Rejected by reviewer."}
        item.approved_by = request.user
        item.save(update_fields=["status", "approved_by", "regression_passed", "regression_status", "regression_result", "updated_at"])
        audit.record(workspace, "review.decided", request=request, review_id=item.id, decision=item.status)
        return Response({**review_row(item), "decision": item.status, "approval_decision": item.status,
                         "regression_passed": item.regression_passed, "auto_apply": False,
                         "apply_allowed": item.status == "APPROVED" and item.regression_passed is True})


class EventStreamRenderer(BaseRenderer):
    """Lets the browser ask for text/event-stream without DRF answering 406."""
    media_type = "text/event-stream"
    format = "sse"

    def render(self, data, accepted_media_type=None, renderer_context=None):
        return data


class ExplainFindingView(APIView):
    """Streams a plain-words explanation as Server-Sent Events."""
    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer, EventStreamRenderer]
    throttle_scope = "assistant"

    def get(self, request, finding_id):
        finding = (VulnerabilityReport.objects.filter(id=finding_id, organization=require_workspace(request))
                   .select_related("scan").first())
        if not finding:
            return fail("Finding not found.", "not_found", 404)
        lines = (finding.scan.original_code or "").splitlines()
        start = max(0, (finding.line_number or 1) - 3)
        context = {"cwe_id": finding.cwe_id, "message": finding.description, "line": finding.line_number,
                   "recommendation": finding.recommendation, "code": "\n".join(lines[start:start + 5])}

        def events():
            for piece in explain_finding(context):
                yield "data: " + piece.replace("\n", "\ndata: ") + "\n\n"
            yield "event: done\ndata: end\n\n"

        response = StreamingHttpResponse(events(), content_type="text/event-stream")
        response["Cache-Control"] = "no-store"
        response["X-Accel-Buffering"] = "no"  # tell nginx not to hold the stream back
        response["Content-Encoding"] = "identity"  # skip gzip so each piece arrives right away
        return response
