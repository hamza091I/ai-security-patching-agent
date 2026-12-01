"""Queue a scan to run in the background, check on it, or cancel it."""
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.api.scan_views import ScanForm
from scanner.models import Project, ScanJob, UsageRecord
from scanner.permissions import WorkspaceRole
from scanner.services import audit
from scanner.services.scan_input import check_scan_input
from scanner.services.scan_runner import ENGINES_FOR
from scanner.tasks import run_scan_job

LIST_COLUMNS = ("id", "status", "progress", "filename", "engines", "project_id", "error_message",
                "created_at", "started_at", "completed_at")


def job_row(job, with_result=False):
    row = {"id": job.id, "status": job.status, "progress": job.progress, "filename": job.filename,
           "engines": job.engines, "project_id": job.project_id, "error": job.error_message or None,
           "created_at": iso(job.created_at), "started_at": iso(job.started_at), "completed_at": iso(job.completed_at)}
    if with_result:
        row["result"] = job.result
    return row


class JobsView(APIView):
    serializer_class = ScanForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "DEVELOPER"}
    throttle_scope = "scan"

    def get(self, request):
        jobs = ScanJob.objects.filter(organization=require_workspace(request)).only(*LIST_COLUMNS).order_by("-created_at")
        return Response(paginate(jobs, request, job_row))

    def post(self, request):
        workspace = require_workspace(request)
        form = ScanForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        problem = check_scan_input(data["code"], data["filename"], data.get("engine"))
        if problem:
            return fail(problem, "invalid_scan_input")
        project = Project.objects.filter(id=data["project_id"], organization=workspace).first() if data.get("project_id") else None
        if data.get("project_id") and not project:
            return fail("That project isn't in this workspace.", "project_not_found", 404)
        key = (request.headers.get("Idempotency-Key") or request.data.get("idempotency_key") or "").strip()[:120] or None
        if key:
            existing = ScanJob.objects.filter(organization=workspace, idempotency_key=key).first()
            if existing:
                return Response({"status": "accepted", "replayed": True, "job": job_row(existing)})
        try:
            with transaction.atomic():
                job = ScanJob.objects.create(organization=workspace, project=project, requested_by=request.user,
                                             filename=data["filename"], source_code=data["code"], idempotency_key=key,
                                             engines=ENGINES_FOR.get(data.get("engine"), ["ast", "bandit", "javascript", "extended"]))
                UsageRecord.objects.create(organization=workspace, metric="scan_jobs", period=timezone.localdate())
        except IntegrityError:  # the same key arrived twice at the same moment
            existing = ScanJob.objects.get(organization=workspace, idempotency_key=key)
            return Response({"status": "accepted", "replayed": True, "job": job_row(existing)})
        transaction.on_commit(lambda: run_scan_job.delay(job.id))
        audit.record(workspace, "scan_job.created", request=request, job_id=job.id)
        return Response({"status": "accepted", "replayed": False, "job": job_row(job)}, status=202)


class JobView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "DEVELOPER"}

    def get(self, request, job_id):
        job = ScanJob.objects.filter(id=job_id, organization=require_workspace(request)).defer("source_code").first()
        if not job:
            return fail("Scan job not found.", "not_found", 404)
        return Response({"status": "success", "job": job_row(job, with_result=True)})

    def post(self, request, job_id):
        """Cancel. Only works while the job is still waiting in the queue."""
        workspace = require_workspace(request)
        updated = ScanJob.objects.filter(id=job_id, organization=workspace, status="PENDING").update(
            status="CANCELLED", progress=100, completed_at=timezone.now())
        if not updated:
            return fail("Only queued jobs can be cancelled.", "not_cancellable", 409)
        audit.record(workspace, "scan_job.cancelled", request=request, job_id=job_id)
        return Response({"status": "success", "job": job_row(ScanJob.objects.defer("source_code").get(id=job_id))})
