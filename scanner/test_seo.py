"""Search engines and link previews."""
from django.test import TestCase, override_settings


@override_settings(PUBLIC_BASE_URL="https://tarmeem.example")
class SeoTests(TestCase):
    def test_robots_hides_private_pages_and_points_to_sitemap(self):
        body = self.client.get("/robots.txt").content.decode()
        self.assertIn("Disallow: /app", body)
        self.assertIn("Disallow: /api/", body)
        self.assertIn("Sitemap: https://tarmeem.example/sitemap.xml", body)

    def test_sitemap_lists_public_pages_only(self):
        body = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("<loc>https://tarmeem.example/privacy</loc>", body)
        self.assertNotIn("/app", body)

    def test_pages_get_absolute_preview_links(self):
        html = self.client.get("/about").content.decode()
        self.assertNotIn("%PUBLIC_BASE_URL%", html)
