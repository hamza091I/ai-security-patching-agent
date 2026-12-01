"""Scans, the findings they produce, and queued scan jobs."""
from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
from django.db import models

from .soft_delete import SoftDeleteModel
from .workspace import Organization, Project


class CodeScan(SoftDeleteModel):
    STATUS_CHOICES = [("PENDING", "Pending Scan"), ("SUCCESS", "Scanned and Patched"), ("FAILED", "Scan Failed")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name="code_scans", null=True, blank=True)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="scans", null=True, blank=True)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, related_name="scans", null=True, blank=True)
    filename = models.CharField(max_length=255, blank=True)
    language = models.CharField(max_length=20, blank=True)
    duration_ms = models.PositiveIntegerField(default=0)
    original_code = models.TextField()
    patched_code = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")
    is_vulnerable = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta(SoftDeleteModel.Meta):
        indexes = [
            models.Index(fields=["organization", "-created_at"], name="scan_org_created"),
            models.Index(fields=["user", "-created_at"], name="scan_user_created"),
        ]

    def __str__(self):
        return f"Scan #{self.id} - {self.status}"


class VulnerabilityReport(models.Model):
    SEVERITY_CHOICES = [("CRITICAL", "Critical"), ("HIGH", "High"), ("MEDIUM", "Medium"), ("LOW", "Low")]
    STATUS_CHOICES = [("OPEN", "Open"), ("IN_PROGRESS", "In progress"), ("FALSE_POSITIVE", "False positive"),
                      ("RESOLVED", "Resolved"), ("REOPENED", "Reopened")]
    scan = models.ForeignKey(CodeScan, on_delete=models.CASCADE, related_name="vulnerabilities")
    # Copied from the scan so workspace-wide lists and stats skip a join.
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="findings", null=True, blank=True)
    cwe_id = models.CharField(max_length=20)
    vulnerability_type = models.CharField(max_length=100)
    engine = models.CharField(max_length=20, blank=True, db_index=True)
    detected_by = ArrayField(models.CharField(max_length=20), default=list, blank=True)  # every engine that saw it
    rule_id = models.CharField(max_length=120, blank=True)
    language = models.CharField(max_length=20, blank=True)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default="HIGH")
    line_number = models.IntegerField(null=True, blank=True)
    description = models.TextField()
    recommendation = models.TextField()
    fix_snippet = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="OPEN")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_findings")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "status", "severity"], name="finding_org_status_sev"),
            models.Index(fields=["organization", "-updated_at"], name="finding_org_updated"),
            models.Index(fields=["organization", "engine"], name="finding_org_engine"),
            GinIndex(fields=["detected_by"], name="finding_detected_by_gin"),
        ]

    def __str__(self):
        return f"{self.cwe_id} ({self.severity}) in scan #{self.scan_id}"


class ScanJob(models.Model):
    STATUS_CHOICES = [("PENDING", "Pending"), ("RUNNING", "Running"), ("SUCCEEDED", "Succeeded"),
                      ("FAILED", "Failed"), ("CANCELLED", "Cancelled")]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="scan_jobs")
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, related_name="scan_jobs", null=True, blank=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, related_name="requested_scan_jobs", null=True, blank=True)
    repository_event = models.ForeignKey("RepositoryEvent", on_delete=models.SET_NULL, related_name="scan_jobs", null=True, blank=True)
    filename = models.CharField(max_length=255, default="sample.py")
    ref = models.CharField(max_length=255, blank=True)
    commit_sha = models.CharField(max_length=100, blank=True)
    engines = models.JSONField(default=list, blank=True)
    source_code = models.TextField()
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="PENDING", db_index=True)
    progress = models.PositiveSmallIntegerField(default=0)
    idempotency_key = models.CharField(max_length=120, null=True, blank=True)
    result = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    retry_count = models.PositiveSmallIntegerField(default=0)
    max_retries = models.PositiveSmallIntegerField(default=2)
    timeout_seconds = models.PositiveIntegerField(default=300)
    heartbeat_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["organization", "idempotency_key"], name="unique_scan_job_idempotency")]
        indexes = [
            models.Index(fields=["organization", "status", "-created_at"], name="scanjob_org_status_created"),
            models.Index(fields=["status", "heartbeat_at"], name="scanjob_status_heartbeat"),
        ]
