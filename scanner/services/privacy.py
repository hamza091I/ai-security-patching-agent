"""Let people take their data with them, or delete their account."""
from django.db import transaction

from scanner.models import CodeScan, Membership, Organization


def export_my_data(user):
    memberships = Membership.objects.filter(user=user).select_related("organization")
    scans = CodeScan.objects.filter(user=user).only("id", "filename", "language", "created_at", "is_vulnerable")[:1000]
    return {
        "account": {"email": user.email, "name": user.get_full_name(), "joined": user.date_joined.isoformat(),
                    "last_login": user.last_login.isoformat() if user.last_login else None},
        "workspaces": [{"name": m.organization.name, "role": m.role, "joined": m.joined_at.isoformat()} for m in memberships],
        "scans": [{"id": s.id, "file": s.filename, "language": s.language, "vulnerable": s.is_vulnerable,
                   "created_at": s.created_at.isoformat()} for s in scans],
    }


def blocking_workspaces(user):
    """Workspaces the user owns that still have other members (ownership must move first)."""
    owned = Organization.objects.filter(owner=user)
    return [org.name for org in owned if org.memberships.exclude(user=user).exists()]


@transaction.atomic
def delete_account(user):
    for organization in Organization.objects.filter(owner=user):
        organization.delete()  # solo workspaces go with their owner
    user.delete()
