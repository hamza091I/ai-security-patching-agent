"""Repository delivery: GitLab publishing, worker hand-off, event history, webhooks."""
import io
import zipfile
from unittest.mock import Mock, patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from scanner.models import (
    Membership,
    Organization,
    RepositoryEvent,
    RepositoryIntegration,
    ScanJob,
)
from scanner.services.provider_clients import ProviderClient
from scanner.services.publish import publish_event
from scanner.services.token_crypto import encrypt_token

GITHUB = "https://github.com/acme/payments"


def zip_archive(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return stream.getvalue()


def finding(cwe="CWE-95", severity="HIGH", line=3, rule="PY-EVAL"):
    return {
        "cwe_id": cwe,
        "rule_id": rule,
        "type": "Code Injection",
        "severity": severity,
        "confidence": 0.9,
        "engine": "ast",
        "line_start": line,
        "line_end": line,
        "message": "eval() executes untrusted input.",
        "recommendation": "Use ast.literal_eval.",
    }


class PublishingBase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="publish-user", password="strong-pass-123")
        self.organization = Organization.objects.create(name="Publishing", slug="publishing", owner=self.user)
        Membership.objects.create(organization=self.organization, user=self.user, role="OWNER")
        self.integration = RepositoryIntegration.objects.create(
            organization=self.organization,
            provider="GITHUB",
            repository_url=GITHUB,
            status="ACTIVE",
            access_token_encrypted=encrypt_token("provider-token"),
            default_branch="main",
            connected_by=self.user,
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def make_event(self, event_type="PULL_REQUEST", payload=None, commit_sha="abc123456789"):
        return RepositoryEvent.objects.create(
            integration=self.integration,
            event_type=event_type,
            ref="feature/login",
            commit_sha=commit_sha,
            payload=payload or {"pull_request": {"number": 7, "head": {"ref": "feature/login", "sha": commit_sha}}},
            status="PROCESSED",
        )

    def make_job(self, event, findings, filename="repo-abc123/src/app.py", status="SUCCEEDED"):
        return ScanJob.objects.create(
            organization=self.organization,
            requested_by=self.user,
            repository_event=event,
            filename=filename,
            ref=event.ref,
            commit_sha=event.commit_sha,
            source_code="value = eval(input())",
            status=status,
            result={"vulnerabilities": findings} if status == "SUCCEEDED" else {},
        )


class GitLabPublishingTests(PublishingBase):
    def setUp(self):
        super().setUp()
        self.integration.provider = "GITLAB"
        self.integration.repository_url = "https://gitlab.com/acme/payments"
        self.integration.save(update_fields=["provider", "repository_url"])

    @override_settings(PROVIDER_PUBLISH_ENABLED=True)
    def test_gitlab_uses_merge_request_note_and_commit_status(self):
        event = self.make_event(payload={"object_attributes": {"iid": 12, "last_commit": {"id": "abc123456789"}}})
        self.make_job(event, [finding(severity="HIGH")])
        response = Mock(status_code=201)
        response.json.return_value = {}
        client = ProviderClient("GITLAB", "provider-token")
        with patch("scanner.services.publish.client_for", return_value=client), patch.object(client, "_request", return_value=response) as request:
            result = publish_event(event)
        paths = [call.args[1] for call in request.call_args_list]
        self.assertIn("/projects/acme%2Fpayments/merge_requests/12/notes", paths)
        self.assertIn("/projects/acme%2Fpayments/statuses/abc123456789", paths)
        self.assertFalse(result["sarif"].get("uploaded", True))


class WorkerIntegrationTests(PublishingBase):
    @override_settings(PROVIDER_PUBLISH_ENABLED=True)
    def test_worker_publishes_after_the_last_job_finishes(self):
        event = self.make_event()
        self.make_job(event, [finding()], filename="repo-abc/src/a.py", status="PENDING")
        self.make_job(event, [finding(severity="LOW")], filename="repo-abc/src/b.py", status="PENDING")
        response = Mock(status_code=201)
        response.json.return_value = {}
        client = ProviderClient("GITHUB", "provider-token")
        with patch("scanner.services.publish.client_for", return_value=client), patch.object(client, "_request", return_value=response):
            call_command("process_scan_jobs", limit=1, verbosity=0)
            event.refresh_from_db()
            self.assertEqual(event.status, "PROCESSED")
            call_command("process_scan_jobs", limit=1, verbosity=0)
        event.refresh_from_db()
        self.assertEqual(event.status, "PUBLISHED")

    @override_settings(PROVIDER_PUBLISH_ENABLED=True)
    def test_manual_sync_creates_event_and_jobs(self):
        archive = zip_archive({"acme-payments-abc/src/app.py": "value = eval(input())"})
        with patch("scanner.services.provider_clients.ProviderClient.download_repository", return_value=archive):
            response = self.client.post(f"/api/v1/integrations/{self.integration.id}/sync/", {}, format="json")
        self.assertEqual(response.status_code, 202)
        event = RepositoryEvent.objects.get(integration=self.integration)
        self.assertEqual(event.event_type, "SYNC")
        self.assertEqual(event.status, "PROCESSED")
        self.assertEqual(event.scan_job_count, 1)
        self.assertEqual(ScanJob.objects.get().repository_event_id, event.id)


class EventHistoryApiTests(PublishingBase):
    def test_delivery_history_is_listed(self):
        event = self.make_event()
        event.last_error = "Timeout"
        event.save(update_fields=["last_error"])
        response = self.client.get(f"/api/v1/integrations/{self.integration.id}/events/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["items"][0]["id"], event.id)
        self.assertEqual(response.data["items"][0]["last_error"], "Timeout")

    @override_settings(PROVIDER_PUBLISH_ENABLED=True)
    def test_manual_publish_endpoint(self):
        event = self.make_event()
        self.make_job(event, [finding()])
        response = Mock(status_code=201)
        response.json.return_value = {}
        client = ProviderClient("GITHUB", "provider-token")
        with patch("scanner.services.publish.client_for", return_value=client), patch.object(client, "_request", return_value=response):
            published = self.client.post(f"/api/v1/integrations/{self.integration.id}/events/{event.id}/publish/", {}, format="json")
        self.assertEqual(published.status_code, 200)
        self.assertEqual(published.data["status"], "published")

    def test_events_are_workspace_scoped(self):
        other_user = User.objects.create_user(username="other", password="strong-pass-123")
        other_org = Organization.objects.create(name="Other", slug="other", owner=other_user)
        other = RepositoryIntegration.objects.create(organization=other_org, provider="GITHUB", repository_url=GITHUB)
        response = self.client.get(f"/api/v1/integrations/{other.id}/events/")
        self.assertEqual(response.status_code, 404)


class WebhookDeliveryTests(PublishingBase):
    @override_settings(GITHUB_WEBHOOK_SECRET="hook-secret")
    def test_branch_deletion_is_ignored(self):
        import hashlib
        import hmac
        import json

        payload = {"ref": "refs/heads/old-branch", "after": "0" * 40, "deleted": True}
        body = json.dumps(payload).encode()
        signature = "sha256=" + hmac.new(b"hook-secret", body, hashlib.sha256).hexdigest()
        response = self.client.post(
            f"/api/v1/webhooks/github/{self.integration.id}/",
            data=body,
            content_type="application/json",
            HTTP_X_GITHUB_EVENT="push",
            HTTP_X_HUB_SIGNATURE_256=signature,
        )
        self.assertEqual(response.status_code, 202)
        event = RepositoryEvent.objects.get(integration=self.integration)
        self.assertEqual(event.status, "IGNORED")
        self.assertEqual(event.ref, "old-branch")
