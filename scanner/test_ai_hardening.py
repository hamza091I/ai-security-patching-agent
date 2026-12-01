from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch

from scanner.analysis.security_scanner import full_security_scan
from scanner.patching.patcher import propose_patch, validate_patch
from scanner.models import Membership, Organization



class AIHardeningTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("hardening", password="strong-pass-123")
        self.org = Organization.objects.create(name="Hardening", slug="hardening", owner=self.user)
        Membership.objects.create(organization=self.org, user=self.user, role="OWNER")
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_scan_api_contains_rag_retrieval(self):
        response = self.client.post("/api/v1/scan/", {"code": "value = eval(user_input)", "filename": "sample.py"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["rag"]["backend"], "KnowledgeVectorStore")
        self.assertEqual(response.data["rag"]["findings"][0]["rag_suggested_fix"]["cwe_id"], "CWE-95")
        self.assertEqual(response.data["llm_advisory"]["status"], "disabled")

    def test_patch_validation_uses_bandit_and_returns_real_test_state(self):
        original = "import subprocess\nsubprocess.run(command, shell=True)"
        result = propose_patch(original)
        before = full_security_scan(original, "sample.py")
        self.assertTrue(any(item["engine"] == "bandit" for item in before["bandit_findings"]))
        self.assertTrue(result["validation"]["rescan"])
        self.assertEqual(result["validation"]["tests"]["status"], "not_run")

    def test_syntactically_valid_but_unchanged_patch_requires_review(self):
        validation = validate_patch("value = eval(user_input)", "value = eval(user_input)")
        self.assertTrue(validation["syntax"])
        self.assertFalse(validation["rescan"])
        self.assertTrue(validation["requires_review"])

    

    def test_assistant_keeps_approval_separate_from_regression(self):
        draft = self.client.post("/api/v1/reviews/", {"code": "value = eval(input())", "filename": "x.py"}, format="json")
        self.assertEqual(draft.status_code, 201)
        approved = self.client.patch(
            f"/api/v1/reviews/{draft.data['request_id']}/",
            {"decision": "APPROVE"},
            format="json",
        )
        self.assertEqual(approved.data["approval_decision"], "APPROVED")
        self.assertIn(approved.data["regression_status"], {"PASSED", "FAILED"})
        self.assertFalse(approved.data["auto_apply"])

    def test_javascript_patch_uses_real_syntax_validator(self):
        validation = validate_patch(
            "const value = eval(input);",
            "const value = 1;",
            "sample.js",
        )
        self.assertTrue(validation["syntax"])
        self.assertEqual(validation["syntax_status"], "valid")
        self.assertEqual(validation["syntax_engine"], "typescript_compiler_api")

    def test_typescript_patch_uses_real_syntax_validator(self):
        validation = validate_patch(
            "const value: string = eval(input);",
            "const value: string = \"safe\";",
            "sample.ts",
        )
        self.assertTrue(validation["syntax"])
        self.assertEqual(validation["syntax_status"], "valid")
        self.assertEqual(validation["syntax_engine"], "typescript_compiler_api")

    def test_invalid_javascript_is_rejected_by_real_parser(self):
        validation = validate_patch(
            "const value = 1;",
            "const value = ;",
            "sample.js",
        )
        self.assertFalse(validation["syntax"])
        self.assertEqual(validation["syntax_status"], "invalid")
        self.assertEqual(validation["syntax_engine"], "typescript_compiler_api")
        self.assertTrue(validation["syntax_diagnostics"])

    def test_ollama_provider_module_remains_available_for_legacy_scan_api(self):
        from scanner.providers.llm import OllamaProvider

        self.assertTrue(callable(OllamaProvider().analyze))

    @patch("scanner.providers.llm.requests.post")
    def test_scan_api_can_use_ollama_advisory_without_breaking(self, mock_post):
        class FakeResponse:
            def raise_for_status(self):
                return None

            def json(self):
                return {"response": '{"summary":"ok","findings":[]}'}

        mock_post.return_value = FakeResponse()
        response = self.client.post(
            "/api/v1/scan/",
            {
                "code": "value = eval(user_input)",
                "filename": "sample.py",
                "use_llm": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["llm_advisory"]["summary"], "ok")
        mock_post.assert_called_once()
