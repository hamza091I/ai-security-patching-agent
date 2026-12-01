from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from scanner.models import CodeScan, Membership, Organization, VulnerabilityReport


class SaaSPackTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("saas-test", email="saas@example.com", password="strong-pass-123")
        self.org = Organization.objects.create(name="SaaS", slug="saas-test", owner=self.user)
        Membership.objects.create(organization=self.org, user=self.user, role="OWNER")
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_openapi_schema_is_public(self):
        client = APIClient()
        response = client.get("/api/schema/?format=json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["openapi"], "3.0.3")

    def test_team_usage_and_pagination_contracts(self):
        self.assertEqual(self.client.get("/api/v1/team/?page=1&page_size=10").status_code, 200)
        usage = self.client.get("/api/v1/usage/")
        self.assertEqual(usage.status_code, 200)
        self.assertEqual(usage.data["plan"], "FREE")

    def test_workspace_overview_returns_live_workspace_signals(self):
        scan = CodeScan.objects.create(
            user=self.user,
            organization=self.org,
            original_code="password = 'unsafe-value'",
            patched_code="password = os.getenv('PASSWORD')",
            status="SUCCESS",
            is_vulnerable=True,
        )
        VulnerabilityReport.objects.create(
            scan=scan,
            organization=self.org,
            cwe_id="CWE-798",
            vulnerability_type="Hardcoded secret",
            severity="CRITICAL",
            description="A literal credential was detected.",
            recommendation="Use a secret manager.",
        )
        response = self.client.get("/api/v1/overview/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["workspace"]["name"], "SaaS")
        self.assertEqual(response.data["stats"]["open_findings"], 1)
        self.assertEqual(response.data["stats"]["critical_findings"], 1)
        self.assertEqual(response.data["recent_scans"][0]["finding_count"], 1)

    def test_api_key_rotation(self):
        created = self.client.post("/api/v1/api-keys/", {"name": "rotate"}, format="json")
        old_prefix = created.data["api_key"]["prefix"]
        rotated = self.client.post(f"/api/v1/api-keys/{old_prefix}/rotate/", {}, format="json")
        self.assertEqual(rotated.status_code, 201)
        self.assertNotEqual(rotated.data["api_key"]["prefix"], old_prefix)

    def test_assistant_requires_explicit_approval(self):
        draft = self.client.post("/api/v1/reviews/", {"code": "value = eval(input())", "filename": "x.py"}, format="json")
        self.assertEqual(draft.status_code, 201)
        self.assertEqual(draft.data["status"], "DRAFT")
        approved = self.client.patch(f"/api/v1/reviews/{draft.data['request_id']}/", {"decision": "APPROVE"}, format="json")
        self.assertEqual(approved.status_code, 200)
        self.assertEqual(approved.data["decision"], "APPROVED")

    def test_password_reset_does_not_disclose_account_existence(self):
        response = APIClient().post("/api/v1/auth/password-reset/", {"email": "missing@example.com"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "accepted")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", PUBLIC_BASE_URL="https://tarmeem.example")
    def test_password_reset_email_contains_tarmeem_reset_link(self):
        response = APIClient().post("/api/v1/auth/password-reset/", {"email": self.user.email}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("https://tarmeem.example/reset-password?", mail.outbox[0].body)

    def test_extended_secret_scan(self):
        response = self.client.post("/api/v1/scan/", {"filename": "config.yaml", "code": "password='super-secret-value'"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any(item["cwe_id"] == "CWE-798" for item in response.data["vulnerabilities"]))
