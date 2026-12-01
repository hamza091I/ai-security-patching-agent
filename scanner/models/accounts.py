"""Account extras: email checks, invites, 2FA, social logins, usage, contact form."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class EmailVerification(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="email_verification")
    token_hash = models.CharField(max_length=128, db_index=True)
    expires_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_verified(self):
        return bool(self.verified_at)

    def expired(self):
        return timezone.now() >= self.expires_at


class TeamInvite(models.Model):
    organization = models.ForeignKey("Organization", on_delete=models.CASCADE, related_name="team_invites")
    email = models.EmailField()
    role = models.CharField(max_length=20, default="DEVELOPER")
    token_hash = models.CharField(max_length=128, db_index=True)
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)


class TwoFactorDevice(models.Model):
    """An authenticator app (TOTP). The secret is encrypted at rest."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="two_factor")
    secret_encrypted = models.TextField()
    confirmed_at = models.DateTimeField(null=True, blank=True)
    last_used_step = models.BigIntegerField(default=0)  # blocks reusing the same code twice
    backup_code_hashes = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_on(self):
        return bool(self.confirmed_at)


class SocialIdentity(models.Model):
    """Links a GitHub/Google account to a user for single sign-on."""
    PROVIDERS = [("github", "GitHub"), ("google", "Google")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="social_identities")
    provider = models.CharField(max_length=20, choices=PROVIDERS)
    provider_user_id = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["provider", "provider_user_id"], name="unique_social_identity")]


class UsageRecord(models.Model):
    organization = models.ForeignKey("Organization", on_delete=models.CASCADE, related_name="usage_records")
    metric = models.CharField(max_length=50)
    quantity = models.PositiveIntegerField(default=1)
    period = models.DateField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["organization", "metric", "period"])]


class AssistantRequest(models.Model):
    """A suggested fix waiting for a human to approve or reject it."""
    STATUS_CHOICES = [("DRAFT", "Draft"), ("APPROVED", "Approved"), ("REJECTED", "Rejected"), ("APPLIED", "Applied")]
    REGRESSION_STATUS_CHOICES = [("NOT_RUN", "Not run"), ("PASSED", "Passed"), ("FAILED", "Failed")]
    organization = models.ForeignKey("Organization", on_delete=models.CASCADE, related_name="assistant_requests")
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    scan = models.ForeignKey("CodeScan", on_delete=models.CASCADE, null=True, blank=True)
    vulnerability_id = models.CharField(max_length=80, blank=True)
    prompt = models.TextField()
    evidence = models.JSONField(default=dict, blank=True)
    proposed_diff = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_assistant_requests")
    regression_passed = models.BooleanField(null=True, blank=True)
    regression_status = models.CharField(max_length=20, choices=REGRESSION_STATUS_CHOICES, default="NOT_RUN")
    regression_result = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=["organization", "status", "-created_at"], name="assistant_org_status")]


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    company = models.CharField(max_length=120, blank=True)
    topic = models.CharField(max_length=40)
    message = models.TextField(max_length=4000)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    emailed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
