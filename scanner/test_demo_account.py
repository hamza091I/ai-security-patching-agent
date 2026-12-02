import secrets

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from django.contrib.auth import get_user_model


class CreateDemoAccountTests(TestCase):
    def test_creates_a_confirmed_account(self):
        call_command("create_demo_account", email="demo@example.com", password=secrets.token_urlsafe(16) + "Aa1!")
        self.assertTrue(get_user_model().objects.filter(email="demo@example.com").exists())

    def test_short_password_gives_a_clear_error(self):
        with self.assertRaisesMessage(CommandError, "DEMO_PASSWORD is not strong enough"):
            call_command("create_demo_account", email="demo@example.com", password="short")
        self.assertFalse(get_user_model().objects.filter(email="demo@example.com").exists())
