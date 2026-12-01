"""Security guarantees: tenant isolation in Postgres, headers, rate limits, patch coverage."""
from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import connection
from django.test import TestCase
from unittest.mock import patch

from rest_framework.test import APIClient
from rest_framework.throttling import ScopedRateThrottle

from scanner.api.auth_views import LoginView

from scanner.models import CodeScan, Membership, Organization, Project
from scanner.patching.fix_library import secure_pattern
from scanner.rules.registry import RULE_REGISTRY
from scanner.services.safe_urls import check_repository_url


class RowLevelSecurityTests(TestCase):
    """Runs queries as a normal (non-superuser) role, like production does."""

    def setUp(self):
        owner = User.objects.create_user("o", email="o@x.com")
        self.a = Organization.objects.create(name="A", slug="a", owner=owner)
        self.b = Organization.objects.create(name="B", slug="b", owner=owner)
        Project.objects.create(organization=self.a, name="a1", slug="a1")
        Project.objects.create(organization=self.b, name="b1", slug="b1")
        with connection.cursor() as cursor:
            cursor.execute("DO $$ BEGIN CREATE ROLE rls_probe NOLOGIN; EXCEPTION WHEN duplicate_object THEN NULL; END $$;")
            cursor.execute("GRANT SELECT, UPDATE ON scanner_project TO rls_probe")

    def count_as_app(self, org_ids):
        with connection.cursor() as cursor:
            cursor.execute("SET LOCAL ROLE rls_probe")
            cursor.execute("SELECT set_config('app.org_ids', %s, true)", [org_ids])
            cursor.execute("SELECT count(*) FROM scanner_project")
            seen = cursor.fetchone()[0]
            cursor.execute("UPDATE scanner_project SET name = 'hacked' WHERE organization_id = %s", [self.b.id])
            changed = cursor.rowcount
            cursor.execute("RESET ROLE")
        return seen, changed

    def test_scoped_request_only_sees_its_own_workspace(self):
        seen, changed = self.count_as_app(str(self.a.id))
        self.assertEqual(seen, 1)
        self.assertEqual(changed, 0)  # can't touch workspace B even with a direct UPDATE

    def test_unscoped_work_like_background_jobs_sees_everything(self):
        self.assertEqual(self.count_as_app("")[0], 2)


class HeaderTests(TestCase):
    def test_security_headers_on_pages_and_api(self):
        page = self.client.get("/login")
        self.assertIn("default-src 'self'", page["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", page["Content-Security-Policy"])
        self.assertEqual(page["X-Frame-Options"], "DENY")
        self.assertEqual(page["X-Content-Type-Options"], "nosniff")
        self.assertIn("camera=()", page["Permissions-Policy"])
        self.assertTrue(page["X-Request-ID"])
        api = self.client.get("/api/v1/auth/session/")
        self.assertEqual(api["Cache-Control"], "no-store")

    def test_request_id_from_client_is_only_kept_when_safe(self):
        self.assertEqual(self.client.get("/health/", HTTP_X_REQUEST_ID="abc12345")["X-Request-ID"], "abc12345")
        self.assertNotIn("<", self.client.get("/health/", HTTP_X_REQUEST_ID="<script>x</script>")["X-Request-ID"])

    def test_errors_never_leak_internals(self):
        response = APIClient().post("/api/v1/auth/login/", "{bad json", content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("Traceback", response.content.decode())
        self.assertIn("request_id", response.json())

    def test_no_directory_listing(self):
        self.assertNotEqual(self.client.get("/static/").status_code, 200)


class RateLimitTests(TestCase):
    # Throttles are switched off for the rest of the suite; turn the real one on here.
    @patch.object(LoginView, "throttle_classes", [ScopedRateThrottle])
    @patch.object(ScopedRateThrottle, "THROTTLE_RATES", {"login": "3/minute"})
    def test_login_is_rate_limited(self):
        cache.clear()
        client = APIClient()
        codes = [client.post("/api/v1/auth/login/", {"email": "a@b.com", "password": "x"}, format="json").status_code for _ in range(5)]
        self.assertEqual(codes[-1], 429)
        cache.clear()


class PatchCoverageTests(TestCase):
    def test_every_registered_cwe_has_a_secure_pattern(self):
        missing = [cwe for cwe in RULE_REGISTRY if not secure_pattern(cwe, "python")]
        self.assertEqual(missing, [])
        self.assertGreaterEqual(len(RULE_REGISTRY), 100)

    def test_patterns_follow_the_language(self):
        self.assertIn("JSON.parse", secure_pattern("CWE-95", "typescript")[0])
        self.assertIn("literal_eval", secure_pattern("CWE-95", "python")[0])


class SSRFTests(TestCase):
    def test_only_public_git_hosts_over_https(self):
        for url in ["http://github.com/a/b", "https://169.254.169.254/a/b", "https://localhost/a/b",
                    "https://user:pw@github.com/a/b", "https://github.com.evil.io/a/b", "https://github.com:8443/a/b"]:
            self.assertIsNotNone(check_repository_url(url), url)
        self.assertIsNone(check_repository_url("https://github.com/owner/repo"))


class SoftDeleteTests(TestCase):
    def test_soft_deleted_rows_hide_but_stay_restorable(self):
        owner = User.objects.create_user("s", email="s@x.com")
        org = Organization.objects.create(name="S", slug="s", owner=owner)
        Membership.objects.create(organization=org, user=owner, role="OWNER")
        scan = CodeScan.objects.create(organization=org, original_code="x")
        scan.soft_delete()
        self.assertFalse(CodeScan.objects.filter(id=scan.id).exists())
        scan.restore()
        self.assertTrue(CodeScan.objects.filter(id=scan.id).exists())
