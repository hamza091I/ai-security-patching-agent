"""Projects group scans (often one per repository)."""
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from scanner.api.common import fail, iso, paginate, require_workspace
from scanner.models import Project
from scanner.permissions import WorkspaceRole
from scanner.services import audit
from scanner.services.safe_urls import check_repository_url


class ProjectForm(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=150)
    repository_url = serializers.URLField(required=False, allow_blank=True, max_length=300)
    default_branch = serializers.RegexField(r"^[\w./-]{1,120}$", required=False, default="main")

    def validate_repository_url(self, value):
        problem = check_repository_url(value) if value else None
        if problem:
            raise serializers.ValidationError(problem)
        return value


def project_row(project):
    return {"id": project.id, "name": project.name, "slug": project.slug, "repository_url": project.repository_url,
            "default_branch": project.default_branch, "scan_count": project.scan_count,
            "open_findings": project.open_findings, "created_at": iso(project.created_at)}


class ProjectsView(APIView):
    serializer_class = ProjectForm
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"POST": "DEVELOPER"}

    def get(self, request):
        projects = (Project.objects.filter(organization=require_workspace(request))
                    .annotate(scan_count=Count("scans", filter=Q(scans__deleted_at__isnull=True), distinct=True),
                              open_findings=Count("scans__vulnerabilities", filter=Q(scans__vulnerabilities__status__in=["OPEN", "REOPENED"]), distinct=True))
                    .order_by("name"))
        return Response(paginate(projects, request, project_row))

    def post(self, request):
        workspace = require_workspace(request)
        form = ProjectForm(data=request.data)
        form.is_valid(raise_exception=True)
        data = form.validated_data
        try:
            with transaction.atomic():
                project = Project.objects.create(organization=workspace, name=data["name"].strip(), slug=slugify(data["name"])[:170],
                                                 repository_url=data.get("repository_url", ""), default_branch=data["default_branch"])
        except IntegrityError:
            return fail("A project with this name already exists.", "duplicate", 409)
        audit.record(workspace, "project.created", request=request, project_id=project.id)
        return Response({"status": "success", "project": {"id": project.id, "name": project.name, "slug": project.slug}}, status=201)


class ProjectView(APIView):
    permission_classes = [IsAuthenticated, WorkspaceRole]
    required_roles = {"DELETE": "ADMIN"}

    def delete(self, request, project_id):
        workspace = require_workspace(request)
        project = Project.objects.filter(id=project_id, organization=workspace).first()
        if not project:
            return fail("Project not found.", "not_found", 404)
        project.soft_delete()
        audit.record(workspace, "project.deleted", request=request, project_id=project_id)
        return Response({"status": "success"})
