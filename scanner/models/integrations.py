"""Connected GitHub/GitLab repositories and the webhook events they send."""
from django.conf import settings
from django.db import models
from django.db.models import Q

from .workspace import Organization


class RepositoryIntegration(models.Model):
    PROVIDER_CHOICES = [("GITHUB", "GitHub"), ("GITLAB", "GitLab")]
    STATUS_CHOICES = [("PENDING", "Pending OAuth"), ("ACTIVE", "Active"), ("DISABLED", "Disabled")]

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="repository_integrations")
    project = models.OneToOneField("Project", on_delete=models.CASCADE, related_name="integration", null=True, blank=True)
    provider = models.CharField(max_length=10, choices=PROVIDER_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")
    repository_url = models.URLField()
    external_account_id = models.CharField(max_length=150, blank=True)
    default_branch = models.CharField(max_length=120, default="main")
    webhook_secret_hash = models.CharField(max_length=64, blank=True)
    access_token_encrypted = models.TextField(blank=True)
    refresh_token_encrypted = models.TextField(blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)
    oauth_state = models.CharField(max_length=120, blank=True)
    oauth_state_created_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    connected_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["organization", "provider", "repository_url"], name="unique_repo_integration")]


class RepositoryEvent(models.Model):
    EVENT_CHOICES = [("PUSH", "Push"), ("PULL_REQUEST", "Pull Request"), ("MERGE_REQUEST", "Merge Request"), ("SYNC", "Manual sync"), ("UNKNOWN", "Unknown")]
    STATUS_CHOICES = [("RECEIVED", "Received"), ("QUEUED", "Queued"), ("PROCESSED", "Processed"), ("PUBLISHED", "Published"), ("IGNORED", "Ignored"), ("INVALID", "Invalid")]

    integration = models.ForeignKey(RepositoryIntegration, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    delivery_id = models.CharField(max_length=200, blank=True)
    ref = models.CharField(max_length=255, blank=True)
    commit_sha = models.CharField(max_length=100, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="RECEIVED")
    attempts = models.PositiveSmallIntegerField(default=0)
    publish_attempts = models.PositiveSmallIntegerField(default=0)
    last_error = models.TextField(blank=True)
    scan_job_count = models.PositiveIntegerField(default=0)
    publish_result = models.JSONField(default=dict, blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["status", "created_at"], name="repo_event_status_created"),
            models.Index(fields=["integration", "-created_at"], name="repo_event_integ_created"),
        ]
        constraints = [models.UniqueConstraint(fields=["integration", "delivery_id"], condition=Q(delivery_id__gt=""), name="unique_integration_delivery")]
