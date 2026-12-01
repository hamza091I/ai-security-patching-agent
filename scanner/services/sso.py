"""Sign in with GitHub or Google (OAuth 2 with state + PKCE)."""
import base64
import hashlib
import secrets
from urllib.parse import urlencode

import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction

from scanner.models import SocialIdentity
from scanner.services.resilience import retry

PROVIDERS = {
    "github": {
        "authorize": "https://github.com/login/oauth/authorize",
        "token": "https://github.com/login/oauth/access_token",
        "scope": "read:user user:email",
        "client_id": lambda: settings.GITHUB_CLIENT_ID, "client_secret": lambda: settings.GITHUB_CLIENT_SECRET,
    },
    "google": {
        "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
        "token": "https://oauth2.googleapis.com/token",
        "scope": "openid email profile",
        "client_id": lambda: settings.GOOGLE_CLIENT_ID, "client_secret": lambda: settings.GOOGLE_CLIENT_SECRET,
    },
}


class SSOError(RuntimeError):
    pass


def enabled_providers():
    return [name for name, conf in PROVIDERS.items() if conf["client_id"]() and conf["client_secret"]()]


def callback_url(provider):
    return f"{settings.PUBLIC_BASE_URL}/api/v1/auth/sso/{provider}/callback/"


def start(provider, session):
    conf = PROVIDERS[provider]
    state, verifier = secrets.token_urlsafe(24), secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    session[f"sso_{provider}"] = {"state": state, "verifier": verifier}
    query = {"client_id": conf["client_id"](), "redirect_uri": callback_url(provider), "scope": conf["scope"],
             "state": state, "response_type": "code", "code_challenge": challenge, "code_challenge_method": "S256"}
    return f"{conf['authorize']}?{urlencode(query)}"


@retry(attempts=3, retry_on=(requests.ConnectionError, requests.Timeout))
def _post_json(url, data):
    response = requests.post(url, data=data, headers={"Accept": "application/json"}, timeout=10)
    response.raise_for_status()
    return response.json()


@retry(attempts=3, retry_on=(requests.ConnectionError, requests.Timeout))
def _get_json(url, token):
    response = requests.get(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"}, timeout=10)
    response.raise_for_status()
    return response.json()


def _profile(provider, token):
    """Return (provider_user_id, verified_email, name). Only verified emails count."""
    if provider == "github":
        user = _get_json("https://api.github.com/user", token)
        emails = _get_json("https://api.github.com/user/emails", token)
        email = next((e["email"] for e in emails if e.get("primary") and e.get("verified")), "")
        return str(user["id"]), email, user.get("name") or user.get("login", "")
    info = _get_json("https://openidconnect.googleapis.com/v1/userinfo", token)
    return str(info["sub"]), info.get("email", "") if info.get("email_verified") else "", info.get("name", "")


def finish(provider, session, state, code):
    saved = session.pop(f"sso_{provider}", None)
    if not saved or not state or not secrets.compare_digest(saved["state"], state) or not code:
        raise SSOError("This sign-in link expired. Please try again.")
    conf = PROVIDERS[provider]
    try:
        token = _post_json(conf["token"], {
            "client_id": conf["client_id"](), "client_secret": conf["client_secret"](), "code": code,
            "redirect_uri": callback_url(provider), "grant_type": "authorization_code", "code_verifier": saved["verifier"],
        }).get("access_token")
        if not token:
            raise SSOError("The provider did not approve the sign-in.")
        provider_id, email, name = _profile(provider, token)
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise SSOError("We couldn't reach the sign-in provider. Try again in a minute.") from exc
    if not email:
        raise SSOError("Your account needs a verified email address.")
    return _link_user(provider, provider_id, email.lower(), name)


@transaction.atomic
def _link_user(provider, provider_id, email, name):
    identity = SocialIdentity.objects.select_related("user").filter(provider=provider, provider_user_id=provider_id).first()
    if identity:
        return identity.user, False
    User = get_user_model()
    user = User.objects.filter(email__iexact=email).first()
    created = user is None
    if created:
        first, _, last = name.partition(" ")
        user = User.objects.create_user(username=email[:150], email=email, first_name=first[:150], last_name=last[:150])
        user.set_unusable_password()
        user.save(update_fields=["password"])
    SocialIdentity.objects.create(user=user, provider=provider, provider_user_id=provider_id, email=email)
    return user, created
