"""Send email through Brevo's web API (HTTPS) instead of SMTP.

Some hosts, like Render's free plan, block SMTP ports, so Gmail SMTP can't connect.
Brevo's API uses normal HTTPS. Turn it on by setting BREVO_API_KEY.
Free plan: 300 emails a day. The sender (DEFAULT_FROM_EMAIL) must be verified in Brevo.
"""
from email.utils import parseaddr

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

API_URL = "https://api.brevo.com/v3/smtp/email"


def _person(address):
    name, email = parseaddr(address)
    return {"email": email, "name": name} if name else {"email": email}


def build_payload(message):
    payload = {
        "sender": _person(message.from_email or settings.DEFAULT_FROM_EMAIL),
        "to": [_person(address) for address in message.to],
        "subject": message.subject,
        "textContent": message.body,
    }
    if message.reply_to:
        payload["replyTo"] = _person(message.reply_to[0])
    return payload


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            if not message.to:
                continue
            try:
                response = requests.post(
                    API_URL, json=build_payload(message), timeout=settings.EMAIL_TIMEOUT,
                    headers={"api-key": settings.BREVO_API_KEY, "accept": "application/json"},
                )
                response.raise_for_status()
            except requests.RequestException:
                if not self.fail_silently:
                    raise
                continue
            sent += 1
        return sent
