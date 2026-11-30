from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from scanner.models import Membership, Organization, Project


class RBACHardeningTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", password="strong-pass-123")
        self.viewer = User.objects.create_user("viewer", password="strong-pass-123")
        self.other = User.objects.create_user("other", password="strong-pass-123")
        self.org = Organization.objects.create(name="Primary", slug="primary", owner=self.owner)
        other_org = Organization.objects.create(name="Other", slug="other", owner=self.other)
        Membership.objects.create(organization=self.org, user=self.owner, role="OWNER")
        Membership.objects.create(organization=self.org, user=self.viewer, role="VIEWER")
        Membership.objects.create(organization=other_org, user=self.other, role="OWNER")
        self.client = APIClient()

    def test_viewer_cannot_create_project_or_api_key(self):
        self.client.force_authenticate(self.viewer)
        project = self.client.post("/api/v1/projects/", {"name": "Should be denied"}, format="json")
        key = self.client.post("/api/v1/api-keys/", {"name": "Should be denied"}, format="json")
        self.assertEqual(project.status_code, 403)
        self.assertEqual(key.status_code, 403)
        self.assertFalse(Project.objects.filter(organization=self.org).exists())

    def test_user_cannot_read_another_workspace_project(self):
        project = Project.objects.create(organization=self.org, name="Private", slug="private")
        self.client.force_authenticate(self.other)
        response = self.client.get("/api/v1/projects/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["projects"], [])
        self.assertNotIn(project.id, [item["id"] for item in response.data["projects"]])
