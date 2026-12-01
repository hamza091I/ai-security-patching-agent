from datetime import timedelta

from django.test import TestCase, override_settings
from django.core.management import call_command
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APIClient
from scanner.analysis.ast_parser import analyze_code_string
from scanner.analysis.javascript_parser import analyze_javascript
from scanner.analysis.bandit_scanner import scan_code as bandit_scan
from scanner.analysis.security_scanner import full_security_scan
from scanner.contracts import validate_finding
from scanner.patching.patcher import propose_patch
from scanner.services.scan_runner import summarize as summarize_findings
from scanner.models import AuditLog, Membership, Organization, Project, RepositoryEvent, RepositoryIntegration, ScanJob
from scanner.services.scan_jobs import recover_stale_jobs, requeue_failed_jobs
from scanner.services.integrations import hash_secret
from scanner.services.token_crypto import decrypt_token, encrypt_token
from scanner.services.provider_clients import ProviderClient, extract_source_files
from scanner.services.provider_actions import ProviderActions
from unittest.mock import Mock, patch
import io
import zipfile
class ContractAndRulesTests(TestCase):
    def test_contract_contains_security_fields(self):
        f=analyze_code_string('value = eval(user_input)')[0]
        self.assertEqual(f['cwe_id'],'CWE-95'); self.assertEqual(f['line_start'],1); self.assertEqual(validate_finding(f),[]); self.assertIn('risk_score',f)
    def test_python_rules(self):
        code='import os\nimport pickle\nos.system(cmd)\npickle.loads(data)\npassword="secret"'
        self.assertEqual({x['cwe_id'] for x in analyze_code_string(code)},{'CWE-78','CWE-502','CWE-798'})
    def test_javascript_rules(self):
        fs=analyze_javascript('element.innerHTML = input; eval(input);','javascript')
        self.assertEqual({x['cwe_id'] for x in fs},{'CWE-79','CWE-95'})
    def test_bandit_adapter_returns_contract(self):
        fs=bandit_scan('import subprocess\nsubprocess.call(user, shell=True)')
        self.assertTrue(any(x['engine']=='bandit' for x in fs)); self.assertTrue(all('line_start' in x for x in fs))
    def test_combined_scan_deduplicates(self):
        result=full_security_scan('value = eval(user_input)'); self.assertTrue(result['all_findings']); self.assertEqual(result['language'],'python')
    def test_patch_is_syntax_valid_and_rescanned(self):
        result=propose_patch('value = eval(user_input)'); self.assertTrue(result['validation']['syntax']); self.assertTrue(result['validation']['rescan']); self.assertIn('ast.literal_eval',result['patched_code'])
from scanner.rag.vector_db import KnowledgeVectorStore
from scanner.rag.rag_engine import SecurityRAGEngine


class RAGVectorStoreTests(TestCase):

    def setUp(self):
        self.store = KnowledgeVectorStore()

    def test_knowledge_base_loads_records(self):
        self.assertGreater(self.store.count(), 0)

    def test_exact_cwe_lookup(self):
        result = self.store.lookup(
            "CWE-89",
            query="SQL injection"
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["cwe_id"], "CWE-89")
        self.assertEqual(result["match"], "exact_cwe")
        self.assertEqual(result["score"], 1.0)

    def test_token_overlap_search(self):
        result = self.store.lookup(
            None,
            query="How to prevent SQL injection in Python database queries"
        )

        self.assertIsNotNone(result)
        self.assertEqual(result["cwe_id"], "CWE-89")
        self.assertEqual(result["match"], "token_overlap")

    def test_unknown_cwe_returns_none(self):
        result = self.store.lookup(
            "CWE-999",
            query="quantum teleportation galaxy"
        )

        self.assertIsNone(result)

    def test_empty_query_returns_none(self):
        result = self.store.lookup(None, query="")

        self.assertIsNone(result)

    def test_rag_engine_enriches_finding(self):
        engine = SecurityRAGEngine(store=self.store)

        findings = [
            {
                "cwe_id": "CWE-89",
                "message": "SQL injection vulnerability detected"
            }
        ]

        result = engine.enrich_findings(findings)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["rag_suggested_fix"]["cwe_id"],
            "CWE-89"
        )


class Phase4ReliabilityTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="phase4-user", password="strong-pass-123")
        self.organization = Organization.objects.create(name="Phase 4 Workspace", slug="phase4-workspace", owner=self.user)
        Membership.objects.create(organization=self.organization, user=self.user, role="OWNER")

    def make_job(self, status="PENDING", retry_count=0):
        return ScanJob.objects.create(
            organization=self.organization,
            requested_by=self.user,
            source_code="safe = True",
            status=status,
            retry_count=retry_count,
            heartbeat_at=timezone.now() - timedelta(hours=1) if status == "RUNNING" else None,
        )

    def test_request_has_canonical_tenant_context(self):
        client = APIClient()
        client.force_authenticate(user=self.user)
        response = client.get("/api/v1/projects/")
        self.assertEqual(response.status_code, 200)

    @override_settings(SCAN_JOB_STALE_SECONDS=60)
    def test_stale_running_job_is_recovered_with_audit_event(self):
        job = self.make_job(status="RUNNING")
        self.assertEqual(recover_stale_jobs(), 1)
        job.refresh_from_db()
        self.assertEqual(job.status, "PENDING")
        self.assertEqual(job.retry_count, 1)
        self.assertTrue(AuditLog.objects.filter(action="scan_job.recovered", metadata__job_id=job.id).exists())

    @override_settings(SCAN_JOB_MAX_RETRIES=2)
    def test_failed_jobs_can_be_requeued_with_a_retry_budget(self):
        job = self.make_job(status="FAILED", retry_count=0)
        self.assertEqual(requeue_failed_jobs(), 1)
        job.refresh_from_db()
        self.assertEqual(job.status, "PENDING")
        self.assertEqual(job.error_message, "Queued for retry by worker policy.")

    @override_settings(SCAN_JOB_MAX_RETRIES=1)
    def test_stale_job_with_exhausted_budget_fails_permanently(self):
        job = self.make_job(status="RUNNING", retry_count=1)
        job.max_retries = 1
        job.save(update_fields=["max_retries"])
        self.assertEqual(recover_stale_jobs(stale_after_seconds=60), 1)
        job.refresh_from_db()
        self.assertEqual(job.status, "FAILED")
        self.assertIn("retry budget", job.error_message)


class Phase5IntegrationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="integration-user", password="strong-pass-123")
        self.organization = Organization.objects.create(name="Integration Workspace", slug="integration-workspace", owner=self.user)
        Membership.objects.create(organization=self.organization, user=self.user, role="OWNER")
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_integration_creates_workspace_project_without_raw_secret(self):
        response = self.client.post("/api/v1/integrations/", {"provider": "GITLAB", "repository_url": "https://gitlab.com/acme/payments", "webhook_secret": "secret-123"}, format="json")
        self.assertEqual(response.status_code, 201)
        integration = RepositoryIntegration.objects.get()
        self.assertEqual(integration.webhook_secret_hash, hash_secret("secret-123"))
        self.assertNotIn("secret-123", response.content.decode())
        self.assertIsNotNone(integration.project_id)

    def test_gitlab_webhook_requires_token_and_records_push(self):
        integration = RepositoryIntegration.objects.create(organization=self.organization, provider="GITLAB", repository_url="https://gitlab.com/acme/payments", webhook_secret_hash=hash_secret("secret-123"))
        payload = {"ref": "refs/heads/main", "after": "abc123", "project": {"web_url": integration.repository_url}}
        response = self.client.post(f"/api/v1/webhooks/gitlab/{integration.id}/", payload, format="json", HTTP_X_GITLAB_EVENT="Push Hook", HTTP_X_GITLAB_TOKEN="secret-123")
        self.assertEqual(response.status_code, 202)
        event = RepositoryEvent.objects.get(integration=integration)
        self.assertEqual(event.event_type, "PUSH")
        self.assertEqual(event.commit_sha, "abc123")

    def test_invalid_webhook_signature_is_rejected(self):
        integration = RepositoryIntegration.objects.create(organization=self.organization, provider="GITLAB", repository_url="https://gitlab.com/acme/payments", webhook_secret_hash=hash_secret("secret-123"))
        response = self.client.post(f"/api/v1/webhooks/gitlab/{integration.id}/", {"ref": "main"}, format="json", HTTP_X_GITLAB_EVENT="Push Hook", HTTP_X_GITLAB_TOKEN="wrong")
        self.assertEqual(response.status_code, 401)
        self.assertFalse(RepositoryEvent.objects.filter(integration=integration).exists())

    @override_settings(GITHUB_CLIENT_ID="client-id", GITHUB_CLIENT_SECRET="client-secret")
    def test_oauth_start_returns_provider_authorization_url(self):
        integration = RepositoryIntegration.objects.create(organization=self.organization, provider="GITHUB", repository_url="https://github.com/acme/payments")
        response = self.client.get(f"/api/v1/integrations/{integration.id}/oauth/start/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("github.com/login/oauth/authorize", response.data["authorization_url"])
        integration.refresh_from_db()
        self.assertTrue(integration.oauth_state)

    def test_provider_client_lists_repositories_without_exposing_token(self):
        response = Mock(status_code=200)
        response.json.return_value = [{"name": "payments", "full_name": "acme/payments", "default_branch": "main", "html_url": "https://github.com/acme/payments"}]
        with patch("scanner.services.provider_clients.requests.request", return_value=response) as request:
            repos = ProviderClient("GITHUB", "secret-token").list_repositories()
        self.assertEqual(repos[0].full_name, "acme/payments")
        self.assertNotIn("secret-token", str(repos))
        self.assertEqual(request.call_args.kwargs["headers"]["Authorization"], "Bearer secret-token")

    def test_remote_archive_extraction_rejects_traversal_and_binary_files(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("repo/main.py", "value = eval(input)")
            archive.writestr("../escape.py", "should not be extracted")
            archive.writestr("repo/image.png", b"\x00\x01")
        files = extract_source_files(stream.getvalue())
        self.assertEqual(files, [("repo/main.py", "value = eval(input)")])

    def test_provider_token_is_reversibly_encrypted_and_not_plaintext(self):
        encrypted = encrypt_token("provider-secret")
        self.assertNotEqual(encrypted, "provider-secret")
        self.assertEqual(decrypt_token(encrypted), "provider-secret")
        self.assertEqual(decrypt_token("not-a-valid-token"), "")

    def test_duplicate_delivery_is_not_recorded_twice(self):
        integration = RepositoryIntegration.objects.create(organization=self.organization, provider="GITLAB", repository_url="https://gitlab.com/acme/payments", webhook_secret_hash=hash_secret("secret-123"), status="ACTIVE")
        payload = {"ref": "refs/heads/main", "after": "abc123"}
        headers = {"X-Gitlab-Event": "Push Hook", "X-Gitlab-Token": "secret-123", "X-Gitlab-Event-UUID": "delivery-1"}
        first = self.client.post(f"/api/v1/webhooks/gitlab/{integration.id}/", payload, format="json", **{f"HTTP_{key.upper().replace('-', '_')}": value for key, value in headers.items()})
        second = self.client.post(f"/api/v1/webhooks/gitlab/{integration.id}/", payload, format="json", **{f"HTTP_{key.upper().replace('-', '_')}": value for key, value in headers.items()})
        self.assertEqual(first.status_code, 202)
        self.assertEqual(second.status_code, 202)
        self.assertEqual(RepositoryEvent.objects.filter(integration=integration).count(), 1)
        self.assertEqual(RepositoryEvent.objects.get(integration=integration).status, "QUEUED")

    def test_github_provider_actions_publish_sarif_comment_and_status(self):
        client = ProviderClient("GITHUB", "provider-token")
        response = Mock(status_code=201)
        response.json.return_value = {"url": "https://api.github.com/sarifs/1"}
        with patch.object(client, "_request", return_value=response) as request:
            actions = ProviderActions(client)
            uploaded = actions.upload_sarif("https://github.com/acme/payments", "abc123", "refs/heads/main", {"version": "2.1.0"})
            actions.comment("https://github.com/acme/payments", 7, "Security scan completed.")
            actions.set_security_status("https://github.com/acme/payments", "abc123", "main", False, "Critical findings detected")
        self.assertEqual(uploaded["provider"], "GITHUB")
        self.assertEqual(request.call_count, 3)
        self.assertIn("code-scanning/sarifs", request.call_args_list[0].args[1])
        self.assertEqual(request.call_args_list[2].kwargs["json"]["state"], "failure")
