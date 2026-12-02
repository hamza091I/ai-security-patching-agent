"""Create a ready-to-use account (email confirmed, with a workspace) for demos and browser tests.

    python manage.py create_demo_account --email demo@tarmeem.app --password 'Demo-Password-123!'

Safe to run twice: an existing account just gets its password reset.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from scanner.models import Membership
from scanner.services import workspaces
from scanner.services.account_tokens import mark_verified


class Command(BaseCommand):
    help = "Create a confirmed demo account with its own workspace."

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--password", required=True)
        parser.add_argument("--name", default="Demo User")
        parser.add_argument("--workspace", default="Demo workspace")

    def handle(self, *args, **options):
        email = options["email"].strip().lower()
        User = get_user_model()
        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            first, _, last = options["name"].partition(" ")
            user = User(username=email, email=email, first_name=first, last_name=last)
        try:
            validate_password(options["password"], user)
        except ValidationError as error:
            raise CommandError("DEMO_PASSWORD is not strong enough: " + " ".join(error.messages)) from None
        user.set_password(options["password"])
        user.save()
        mark_verified(user)
        if not Membership.objects.filter(user=user).exists():
            workspaces.create_workspace(user, options["workspace"])
        self.stdout.write(self.style.SUCCESS(f"Demo account ready: {email}"))
