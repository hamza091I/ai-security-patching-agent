from unittest import mock

from django.core.mail import EmailMessage
from django.test import SimpleTestCase, override_settings

from scanner.services.brevo_email import API_URL, BrevoEmailBackend, build_payload


@override_settings(BREVO_API_KEY="test-key", DEFAULT_FROM_EMAIL="Tarmeem <team@example.com>", EMAIL_TIMEOUT=5)
class BrevoEmailTests(SimpleTestCase):
    def message(self):
        return EmailMessage(subject="Hi", body="Hello", to=["a@example.com"], reply_to=["b@example.com"])

    def test_payload_has_sender_recipients_and_reply_to(self):
        payload = build_payload(self.message())
        self.assertEqual(payload["sender"], {"email": "team@example.com", "name": "Tarmeem"})
        self.assertEqual(payload["to"], [{"email": "a@example.com"}])
        self.assertEqual(payload["replyTo"], {"email": "b@example.com"})
        self.assertEqual(payload["textContent"], "Hello")

    def test_posts_to_brevo_over_https(self):
        with mock.patch("scanner.services.brevo_email.requests.post") as post:
            post.return_value.raise_for_status.return_value = None
            sent = BrevoEmailBackend().send_messages([self.message()])
        self.assertEqual(sent, 1)
        self.assertEqual(post.call_args.args[0], API_URL)
        self.assertEqual(post.call_args.kwargs["headers"]["api-key"], "test-key")
        self.assertEqual(post.call_args.kwargs["timeout"], 5)

    def test_errors_raise_so_the_task_can_retry(self):
        import requests
        with mock.patch("scanner.services.brevo_email.requests.post", side_effect=requests.ConnectionError("down")):
            with self.assertRaises(OSError):
                BrevoEmailBackend().send_messages([self.message()])
