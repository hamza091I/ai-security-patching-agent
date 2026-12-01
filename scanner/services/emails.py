"""Every email the app sends. Sending happens in the background worker."""
from django.conf import settings

from scanner.tasks import send_email_task


def _queue(subject, body, to, reply_to=None):
    send_email_task.delay(subject, body, list(to), reply_to)


def send_password_reset(email, link):
    _queue("Reset your Tarmeem password",
           f"Someone asked to reset your Tarmeem password.\n\nChoose a new one here (valid for 3 days):\n{link}\n\n"
           "If this wasn't you, ignore this email. Your password stays the same.", [email])


def send_verify_email(email, link):
    _queue("Confirm your email for Tarmeem", f"Welcome to Tarmeem!\n\nConfirm your email here:\n{link}\n", [email])


def send_team_invite(email, workspace_name, inviter, link):
    _queue(f"{inviter} invited you to {workspace_name} on Tarmeem",
           f"{inviter} wants you on the {workspace_name} workspace.\n\nJoin here (valid for 7 days):\n{link}\n", [email])


def send_contact_message(message):
    body = (f"New message from the Tarmeem contact form\n\nName: {message.name}\nEmail: {message.email}\n"
            f"Company: {message.company or '-'}\nTopic: {message.topic}\n\n{message.message}\n")
    _queue(f"[Contact] {message.topic} - {message.name}", body, [settings.CONTACT_INBOX], reply_to=message.email)


def send_critical_alert(emails, workspace_name, count, link):
    _queue(f"{count} critical finding(s) in {workspace_name}",
           f"A scan in {workspace_name} found {count} critical issue(s).\n\nReview them: {link}\n", emails)
