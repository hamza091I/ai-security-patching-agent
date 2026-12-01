"""End-to-end API tests for the main flows: scan, history, findings, jobs, keys, projects."""
from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from scanner.models import CodeScan, Membership, Organization, Project, ScanJob, VulnerabilityReport

STRONG = "Correct-Horse-42!"


def workspace_user(name="dev", role="OWNER"):
    user = User.objects.create_user(name, email=f"{name}@example.com", password=STRONG)
    org = Organization.objects.create(name=f"{name} ws", slug=f"{name}-ws", owner=user)
    Membership.objects.create(organization=org, user=user, role=role)
    client = APIClient()
    client.force_authenticate(user=user)
    return user, org, client


class ScanApiTests(TestCase):
    def setUp(self):
        self.user, self.org, self.client = workspace_user()

    def scan(self, code, filename="x.py", **extra):
        return self.client.post("/api/v1/scan/", {"code": code, "filename": filename, **extra}, format="json")

    def test_scan_returns_findings_with_engine_and_a_patch_for_each(self):
        response = self.scan("import os\nos.system(user_input)\nvalue = eval(data)")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["is_vulnerable"])
        self.assertEqual(response.data["summary"]["total_findings"], len(response.data["vulnerabilities"]))
        for finding in response.data["vulnerabilities"]:
            self.assertIn(finding["engine"], {"ast", "bandit", "extended", "catalog"})
            self.assertIn(finding["engine"], finding["detected_by"])
            self.assertIn(finding["fix"]["kind"], {"exact", "pattern", "advice"})
        eval_fix = next(f["fix"] for f in response.data["vulnerabilities"] if f["cwe_id"] == "CWE-95")
        self.assertEqual(eval_fix["kind"], "exact")
        self.assertIn("literal_eval", eval_fix["after"])

    def test_each_language_engine_runs(self):
        cases = [("python", "x.py", "import pickle\npickle.loads(blob)"),
                 ("javascript", "x.js", "el.innerHTML = location.hash;"),
                 ("typescript", "x.ts", "const v: any = eval(input);"),
                 ("iac", "Dockerfile", "FROM python:3.12\nUSER root\n")]
        for engine, filename, code in cases:
            response = self.scan(code, filename, engine=engine)
            self.assertEqual(response.status_code, 200, (engine, response.data))
            self.assertTrue(response.data["vulnerabilities"], engine)

    def test_bad_input_is_rejected_on_the_server(self):
        self.assertEqual(self.scan("").status_code, 400)
        self.assertEqual(self.scan("def broken(:").status_code, 400)
        self.assertEqual(self.scan("x = 1", filename="../etc/passwd").status_code, 400)
        self.assertEqual(self.scan("x = 1", filename="x.exe").status_code, 400)
        self.assertEqual(self.scan("x = 1", filename="x.py", engine="javascript").status_code, 400)
        self.assertEqual(self.scan("x = 1", engine="cobol").status_code, 400)

    def test_viewer_cannot_scan(self):
        _, _, viewer = workspace_user("viewer", role="VIEWER")
        response = viewer.post("/api/v1/scan/", {"code": "x = 1", "filename": "x.py"}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_idempotency_key_prevents_double_scans(self):
        headers = {"HTTP_IDEMPOTENCY_KEY": "click-123"}
        first = self.client.post("/api/v1/scan/", {"code": "value = eval(x)", "filename": "a.py"}, format="json", **headers)
        again = self.client.post("/api/v1/scan/", {"code": "value = eval(x)", "filename": "a.py"}, format="json", **headers)
        self.assertEqual(first.data["scan_id"], again.data["scan_id"])
        self.assertEqual(again["Idempotent-Replayed"], "true")
        self.assertEqual(CodeScan.objects.count(), 1)
        other = self.client.post("/api/v1/scan/", {"code": "x = 2", "filename": "a.py"}, format="json", **headers)
        self.assertEqual(other.status_code, 422)

    def test_history_is_paginated_and_has_no_n_plus_one(self):
        for index in range(30):
            scan = CodeScan.objects.create(organization=self.org, user=self.user, original_code="x", filename=f"{index}.py")
            VulnerabilityReport.objects.create(scan=scan, organization=self.org, cwe_id="CWE-95", vulnerability_type="eval",
                                               description="d", recommendation="r")
        with CaptureQueriesContext(connection) as queries:
            response = self.client.get("/api/v1/scans/?page=2&page_size=10")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["items"]), 10)
        self.assertEqual(response.data["total"], 30)
        self.assertEqual(response.data["items"][0]["finding_count"], 1)
        self.assertLessEqual(len(queries), 4)  # memberships, count, page (+ savepoint noise)

    def test_findings_filter_search_and_update(self):
        self.scan("value = eval(data)")
        listed = self.client.get("/api/v1/findings/?q=CWE-95")
        self.assertEqual(listed.status_code, 200)
        finding = listed.data["items"][0]
        updated = self.client.patch(f"/api/v1/findings/{finding['id']}/", {"status": "RESOLVED"}, format="json")
        self.assertEqual(updated.data["finding_status"], "RESOLVED")
        self.assertEqual(self.client.patch(f"/api/v1/findings/{finding['id']}/", {"status": "NOPE"}, format="json").status_code, 400)
        self.assertEqual(self.client.get("/api/v1/findings/?status=resolved").data["total"], 1)

    def test_scan_detail_and_soft_delete(self):
        scan_id = self.scan("value = eval(data)").data["scan_id"]
        self.assertEqual(self.client.get(f"/api/v1/scans/{scan_id}/").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/v1/scans/{scan_id}/").status_code, 200)
        self.assertEqual(self.client.get(f"/api/v1/scans/{scan_id}/").status_code, 404)
        self.assertTrue(CodeScan.all_objects.filter(id=scan_id, deleted_at__isnull=False).exists())

    def test_overview_engines_and_export(self):
        self.scan("value = eval(data)")
        overview = self.client.get("/api/v1/overview/")
        self.assertEqual(overview.data["stats"]["open_findings"], len(VulnerabilityReport.objects.all()))
        self.assertEqual(len(overview.data["trend"]), 14)
        engines = self.client.get("/api/v1/engines/").data
        self.assertGreater(engines["total_rules"], 100)
        for name in ("ast", "bandit"):  # both saw the eval; both get credit
            self.assertGreaterEqual(next(e for e in engines["engines"] if e["id"] == name)["findings"], 1)
        sarif = self.client.get("/api/v1/reports/export/?type=sarif")
        self.assertIn("CWE-95", b"".join(sarif.streaming_content).decode())
        csv = self.client.get("/api/v1/reports/export/?type=csv")
        self.assertTrue(b"".join(csv.streaming_content).startswith(b"id,scan_id"))

    def test_scan_job_is_idempotent_and_worker_completes_it(self):
        headers = {"HTTP_IDEMPOTENCY_KEY": "build-001"}
        first = self.client.post("/api/v1/scan-jobs/", {"code": "value = eval(x)", "filename": "w.py"}, format="json", **headers)
        self.assertEqual(first.status_code, 202)
        job_id = first.data["job"]["id"]
        replay = self.client.post("/api/v1/scan-jobs/", {"code": "x = 1", "filename": "w.py"}, format="json", **headers)
        self.assertTrue(replay.data["replayed"])
        call_command("process_scan_jobs", limit=1, no_publish=True, verbosity=0)
        detail = self.client.get(f"/api/v1/scan-jobs/{job_id}/").data["job"]
        self.assertEqual(detail["status"], "SUCCEEDED")
        self.assertTrue(ScanJob.objects.get(pk=job_id).result["scan_id"])

    def test_pending_job_can_be_cancelled_once(self):
        job_id = self.client.post("/api/v1/scan-jobs/", {"code": "x = 1", "filename": "a.py"}, format="json").data["job"]["id"]
        self.assertEqual(self.client.post(f"/api/v1/scan-jobs/{job_id}/").data["job"]["status"], "CANCELLED")
        self.assertEqual(self.client.post(f"/api/v1/scan-jobs/{job_id}/").status_code, 409)


class WorkspaceResourceTests(TestCase):
    def setUp(self):
        self.user, self.org, self.client = workspace_user()

    def test_projects_validate_urls_and_stay_in_workspace(self):
        bad = self.client.post("/api/v1/projects/", {"name": "x", "repository_url": "http://169.254.169.254/latest"}, format="json")
        self.assertEqual(bad.status_code, 400)
        made = self.client.post("/api/v1/projects/", {"name": "Payments API", "repository_url": "https://github.com/a/b"}, format="json")
        self.assertEqual(made.status_code, 201)
        self.assertEqual(self.client.post("/api/v1/projects/", {"name": "Payments API"}, format="json").status_code, 409)
        _, _, stranger = workspace_user("stranger")
        self.assertEqual(stranger.get("/api/v1/projects/").data["total"], 0)
        self.assertEqual(stranger.delete(f"/api/v1/projects/{made.data['project']['id']}/").status_code, 404)

    def test_api_keys_shown_once_and_work_as_bearer(self):
        created = self.client.post("/api/v1/api-keys/", {"name": "CI"}, format="json")
        raw = created.data["api_key"]["token"]
        robot = APIClient()
        self.assertEqual(robot.get("/api/v1/projects/", HTTP_AUTHORIZATION=f"Bearer {raw}").status_code, 200)
        self.assertNotIn("token", self.client.get("/api/v1/api-keys/").data["items"][0])
        self.assertEqual(robot.get("/api/v1/api-keys/", HTTP_AUTHORIZATION=f"Bearer {raw}").status_code, 403)
        prefix = created.data["api_key"]["prefix"]
        self.client.post(f"/api/v1/api-keys/{prefix}/revoke/")
        self.assertEqual(robot.get("/api/v1/projects/", HTTP_AUTHORIZATION=f"Bearer {raw}").status_code, 401)

    def test_audit_log_lists_actions_for_admins_only(self):
        self.client.post("/api/v1/projects/", {"name": "Audit me"}, format="json")
        logs = self.client.get("/api/v1/audit-logs/")
        self.assertEqual(logs.status_code, 200)
        self.assertEqual(logs.data["items"][0]["action"], "project.created")
        _, org, dev = workspace_user("dev2", role="DEVELOPER")
        self.assertEqual(dev.get("/api/v1/audit-logs/").status_code, 403)

    def test_review_queue_needs_admin_decision(self):
        draft = self.client.post("/api/v1/reviews/", {"code": "value = eval(input())", "filename": "x.py"}, format="json")
        self.assertEqual(draft.status_code, 201)
        self.assertFalse(draft.data["auto_apply"])
        decided = self.client.patch(f"/api/v1/reviews/{draft.data['id']}/", {"decision": "APPROVE"}, format="json")
        self.assertEqual(decided.data["decision"], "APPROVED")
        again = self.client.patch(f"/api/v1/reviews/{draft.data['id']}/", {"decision": "REJECT"}, format="json")
        self.assertEqual(again.status_code, 409)

    def test_explanation_streams_as_server_sent_events(self):
        self.client.post("/api/v1/scan/", {"code": "value = eval(data)", "filename": "x.py"}, format="json")
        finding = VulnerabilityReport.objects.first()
        response = self.client.get(f"/api/v1/findings/{finding.id}/explain/")
        self.assertEqual(response["Content-Type"], "text/event-stream")
        body = b"".join(response.streaming_content).decode()
        self.assertIn("What's wrong", body)
        self.assertIn("event: done", body)

    def test_project_list_queries_do_not_grow_with_rows(self):
        for index in range(15):
            Project.objects.create(organization=self.org, name=f"p{index}", slug=f"p{index}")
        with CaptureQueriesContext(connection) as queries:
            self.client.get("/api/v1/projects/")
        self.assertLessEqual(len(queries), 4)
