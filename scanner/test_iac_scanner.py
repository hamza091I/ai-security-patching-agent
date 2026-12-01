from django.test import SimpleTestCase

from scanner.analysis.iac_scanner import scan_iac_docker
from scanner.patching.patcher import propose_patch


class IaCScannerTests(SimpleTestCase):
    def test_docker_rules_capture_multiple_findings(self):
        code = "FROM nginx\nUSER root\nRUN curl https://example.test/install.sh | sh\n"
        findings = scan_iac_docker(code, "Dockerfile")
        rules = {finding["rule_id"] for finding in findings}
        self.assertIn("docker-root-user", rules)
        self.assertIn("docker-curl-pipe-shell", rules)
        self.assertIn("docker-latest-tag", rules)

    def test_kubernetes_rules_include_evidence_and_line(self):
        code = "apiVersion: v1\nspec:\n  hostNetwork: true\n  containers:\n    - name: app\n      securityContext:\n        privileged: true\n"
        findings = scan_iac_docker(code, "deployment.yaml")
        self.assertTrue(findings)
        self.assertTrue(all(item["line_start"] for item in findings))
        self.assertTrue(any(item["rule_id"] == "k8s-host-network" for item in findings))

    def test_safe_configuration_is_quiet(self):
        code = "FROM python:3.12-slim\nUSER app\n"
        self.assertEqual(scan_iac_docker(code, "Dockerfile"), [])

    def test_proposal_is_reviewable_and_does_not_execute(self):
        code = "FROM python:3.12\nUSER root\n"
        proposal = propose_patch(code, "Dockerfile")
        self.assertIn("USER app", proposal["patched_code"])
        self.assertTrue(proposal["changes"])
        self.assertTrue(proposal["validation"]["requires_review"])
