"""Create workspaces, invite people, and let them join."""
import hashlib
import secrets

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.text import slugify

from scanner.models import Membership, Organization, TeamInvite
from scanner.services import audit, emails

INVITE_DAYS = 7


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def unique_slug(name):
    base = slugify(name)[:150] or "workspace"
    for _ in range(5):
        slug = f"{base}-{secrets.token_hex(3)}"
        if not Organization.objects.filter(slug=slug).exists():
            return slug
    return f"{base}-{secrets.token_hex(6)}"


@transaction.atomic
def create_workspace(user, name, request=None):
    for _ in range(3):
        try:
            with transaction.atomic():
                organization = Organization.objects.create(name=name, slug=unique_slug(name), owner=user)
                break
        except IntegrityError:  # two requests picked the same slug at the same moment
            continue
    else:
        raise RuntimeError("Could not pick a unique workspace address.")
    Membership.objects.create(organization=organization, user=user, role="OWNER")
    audit.record(organization, "workspace.created", request=request, actor=user)
    return organization


def invite(organization, email, role, inviter, request=None):
    email = email.strip().lower()
    TeamInvite.objects.filter(organization=organization, email=email, accepted_at__isnull=True).delete()
    raw = secrets.token_urlsafe(32)
    item = TeamInvite.objects.create(organization=organization, email=email, role=role, token_hash=_hash(raw),
                                     invited_by=inviter, expires_at=timezone.now() + timezone.timedelta(days=INVITE_DAYS))
    link = f"{settings.PUBLIC_BASE_URL}/signup?invite={raw}"
    emails.send_team_invite(email, organization.name, inviter.get_full_name() or inviter.email, link)
    audit.record(organization, "team.invite_created", request=request, actor=inviter, email=email, role=role)
    return item


def find_open_invite(raw_token):
    if not raw_token:
        return None
    return (TeamInvite.objects.select_related("organization")
            .filter(token_hash=_hash(raw_token), accepted_at__isnull=True, expires_at__gt=timezone.now()).first())


@transaction.atomic
def accept_invite(user, raw_token, request=None):
    item = find_open_invite(raw_token)
    if item is None or item.email.lower() != (user.email or "").lower():
        return None
    TeamInvite.objects.filter(pk=item.pk, accepted_at__isnull=True).update(accepted_at=timezone.now())
    Membership.objects.get_or_create(organization=item.organization, user=user, defaults={"role": item.role})
    audit.record(item.organization, "team.invite_accepted", request=request, actor=user)
    return item.organization
