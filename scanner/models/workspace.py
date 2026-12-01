"""Workspaces (organizations), who is in them, projects, API keys, audit trail."""
import secrets

from django.conf import settings
from django.db import models
from django.utils import timezone

from .soft_delete import SoftDeleteModel


class Organization(models.Model):
    PLAN_CHOICES = [("FREE", "Free"), ("PRO", "Pro"), ("ENTERPRISE", "Enterprise")]
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_organizations")
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="FREE")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Membership(models.Model):
    ROLE_CHOICES = [("OWNER", "Owner"), ("ADMIN", "Admin"), ("DEVELOPER", "Developer"), ("VIEWER", "Viewer")]
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organization_memberships")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="DEVELOPER")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["organization", "user"], name="unique_organization_member")]
        indexes = [models.Index(fields=["user", "joined_at"], name="membership_user_joined")]


class Project(SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="projects")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170)
    repository_url = models.URLField(blank=True)
    default_branch = models.CharField(max_length=120, default="main")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta(SoftDeleteModel.Meta):
        constraints = [models.UniqueConstraint(fields=["organization", "slug"], name="unique_project_slug_per_org")]

    def __str__(self):
        return f"{self.organization_id}/{self.slug}"


class APIKey(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="api_keys")
    name = models.CharField(max_length=100)
    prefix = models.CharField(max_length=12, unique=True)
    key_hash = models.CharField(max_length=128)
    last_used_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def generate_raw_key():
        return "sa_" + secrets.token_urlsafe(32)

    def revoke(self):
        self.revoked_at = timezone.now()
        self.save(update_fields=["revoked_at"])


class AuditLog(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="audit_logs")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=120)
    request_id = models.CharField(max_length=80, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["organization", "-created_at"], name="audit_org_created")]
