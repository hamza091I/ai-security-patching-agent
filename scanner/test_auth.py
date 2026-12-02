"""Sign up, onboarding, sign in (with lockout and 2FA), password reset, invites, privacy."""
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from scanner.models import Membership, Organization, TeamInvite
from scanner.services import totp

STRONG = "Correct-Horse-42!"


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class SignupAndOnboardingTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def signup(self, email="sara@gmail.com", password=STRONG, **extra):
        return self.client.post("/api/v1/auth/signup/", {"name": "Sara Ali", "email": email, "password": password, **extra}, format="json")

    def test_signup_then_create_workspace_with_invites(self):
        response = self.signup()
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["needs_onboarding"])
        session = self.client.get("/api/v1/auth/session/").data
        self.assertTrue(session["authenticated"])
        self.assertTrue(session["needs_onboarding"])
        self.assertFalse(session["user"]["email_verified"])
        blocked = self.client.post("/api/v1/workspaces/", {"name": "Too early"}, format="json")
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked.json()["code"], "email_not_verified")
        token = next(m for m in mail.outbox if "Confirm" in m.subject).body.split("token=")[1].split()[0]
        self.assertEqual(self.client.post("/api/v1/auth/verify-email/", {"token": token}, format="json").status_code, 200)
        self.assertTrue(self.client.get("/api/v1/auth/session/").data["user"]["email_verified"])
        made = self.client.post("/api/v1/workspaces/", {"name": "Acme Security", "invites": [
            {"email": "omar@gmail.com", "role": "ADMIN"}, {"email": "lina@gmail.com", "role": "VIEWER"}]}, format="json")
        self.assertEqual(made.status_code, 201)
        self.assertEqual(made.data["workspace"]["role"], "OWNER")
        self.assertEqual(TeamInvite.objects.count(), 2)
        self.assertEqual(self.client.get("/api/v1/auth/session/").data["workspace"]["name"], "Acme Security")
        self.assertTrue(any("invited you" in m.subject for m in mail.outbox))

    def test_weak_passwords_and_duplicate_emails_are_refused(self):
        for weak in ["short", "alllowercaseletters", "123456789012", "password1234"]:
            response = self.signup(password=weak)
            self.assertEqual(response.status_code, 400, weak)
            self.assertIn("password", response.data["fields"])
        self.assertEqual(self.signup().status_code, 201)
        self.client = APIClient()
        self.assertEqual(self.signup(email="SARA@gmail.com").status_code, 400)

    def test_invite_link_joins_the_existing_workspace(self):
        owner = User.objects.create_user("owner", email="owner@gmail.com", password=STRONG)
        org = Organization.objects.create(name="Team", slug="team", owner=owner)
        Membership.objects.create(organization=org, user=owner, role="OWNER")
        from scanner.services.workspaces import invite
        invite(org, "new@gmail.com", "DEVELOPER", owner)
        token = mail.outbox[-1].body.split("invite=")[1].split()[0]
        response = self.signup(email="new@gmail.com", invite=token)
        self.assertFalse(response.data["needs_onboarding"])
        self.assertTrue(response.data["email_verified"])  # the invite proved the inbox
        self.assertEqual(self.client.get("/api/v1/overview/").status_code, 200)
        self.assertTrue(Membership.objects.filter(organization=org, user__email="new@gmail.com", role="DEVELOPER").exists())


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class LoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("sara@gmail.com", email="sara@gmail.com", password=STRONG, first_name="Sara")
        self.client = APIClient()

    def login(self, password=STRONG, email="sara@gmail.com"):
        return self.client.post("/api/v1/auth/login/", {"email": email, "password": password}, format="json")

    def test_login_logout(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["welcome_name"], "Sara")
        self.assertEqual(self.client.post("/api/v1/auth/logout/").status_code, 200)
        self.assertFalse(self.client.get("/api/v1/auth/session/").data["authenticated"])

    def test_wrong_password_gives_one_generic_message_then_locks(self):
        first = self.login(password="nope")
        self.assertEqual(first.data["message"], "That email and password don't match.")
        self.assertEqual(self.login(email="ghost@gmail.com").data["message"], first.data["message"])
        for _ in range(8):
            self.login(password="nope")
        self.assertEqual(self.login().status_code, 429)  # even the right password waits now

    def test_two_factor_setup_and_login(self):
        self.client.force_authenticate(self.user)
        setup = self.client.get("/api/v1/auth/2fa/setup/").data
        self.assertTrue(setup["qr"].startswith("data:image/svg+xml"))
        code = totp._code_at(setup["secret"], totp.current_step())
        confirmed = self.client.post("/api/v1/auth/2fa/setup/", {"code": code}, format="json")
        self.assertEqual(len(confirmed.data["backup_codes"]), 8)
        self.client = APIClient()
        self.assertTrue(self.login().data["two_factor_required"])
        self.assertFalse(self.client.get("/api/v1/auth/session/").data["authenticated"])
        self.assertEqual(self.client.post("/api/v1/auth/login/2fa/", {"code": "000000"}, format="json").status_code, 400)
        backup = confirmed.data["backup_codes"][0]
        self.assertEqual(self.client.post("/api/v1/auth/login/2fa/", {"code": backup}, format="json").status_code, 200)
        self.assertTrue(self.client.get("/api/v1/auth/session/").data["user"]["two_factor"])

    def test_password_reset_flow_is_single_use_and_silent_about_accounts(self):
        unknown = self.client.post("/api/v1/auth/password-reset/", {"email": "ghost@gmail.com"}, format="json")
        known = self.client.post("/api/v1/auth/password-reset/", {"email": "sara@gmail.com"}, format="json")
        self.assertEqual(unknown.data, known.data)
        link = mail.outbox[-1].body.split("\n")[3]
        uid, token = link.split("uid=")[1].split("&token=")
        new = "Brand-New-Pass-77"
        ok = self.client.post("/api/v1/auth/password-reset/confirm/", {"uid": uid, "token": token, "password": new}, format="json")
        self.assertEqual(ok.status_code, 200)
        again = self.client.post("/api/v1/auth/password-reset/confirm/", {"uid": uid, "token": token, "password": new + "x"}, format="json")
        self.assertEqual(again.status_code, 400)
        self.assertEqual(self.login(password=new).status_code, 200)

    def test_export_and_delete_my_account(self):
        self.login()
        export = self.client.get("/api/v1/me/data/")
        self.assertIn(b"sara@gmail.com", export.content)
        self.assertEqual(self.client.delete("/api/v1/me/data/", {"password": "wrong"}, format="json").status_code, 400)
        self.assertEqual(self.client.delete("/api/v1/me/data/", {"password": STRONG}, format="json").status_code, 200)
        self.assertFalse(User.objects.filter(email="sara@gmail.com").exists())


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class EmailVerificationTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.client.post("/api/v1/auth/signup/", {"name": "Lina", "email": "lina@gmail.com", "password": STRONG}, format="json")

    def test_account_pages_stay_open_until_confirmed(self):
        self.assertEqual(self.client.get("/api/v1/auth/session/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/me/data/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/findings/").status_code, 403)

    def test_resend_sends_a_new_link_and_old_one_stops_working(self):
        old = mail.outbox[-1].body.split("token=")[1].split()[0]
        self.assertEqual(self.client.post("/api/v1/auth/verify-email/resend/").status_code, 200)
        new = mail.outbox[-1].body.split("token=")[1].split()[0]
        self.assertNotEqual(old, new)
        self.assertEqual(self.client.post("/api/v1/auth/verify-email/", {"token": old}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/v1/auth/verify-email/", {"token": new}, format="json").status_code, 200)
        self.assertEqual(self.client.post("/api/v1/auth/verify-email/", {"token": new}, format="json").status_code, 400)

    def test_people_created_before_this_feature_are_not_locked_out(self):
        User.objects.create_user("old@gmail.com", email="old@gmail.com", password=STRONG)
        other = APIClient()
        other.post("/api/v1/auth/login/", {"email": "old@gmail.com", "password": STRONG}, format="json")
        self.assertTrue(other.get("/api/v1/auth/session/").data["user"]["email_verified"])
