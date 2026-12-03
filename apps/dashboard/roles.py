"""Staff roles: which dashboard sections each kind of staff account may use.

Each role is a Django auth Group (created automatically after `migrate`). A staff
member can hold several roles; their access is the union of those roles' sections.
Superusers always have every section, plus Staff & Users and the Django admin.

Section names are the keys used by the dashboard views: "applications",
"reservations", "settings", and the slugs in resources.py ("events", "staff-picks", ...).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Role:
    key: str
    name: str          # also the auth Group name
    description: str
    sections: frozenset


ROLES = [
    Role(
        key="membership",
        name="Membership Officer",
        description="Membership card applications: review, approve or reject, ID documents, PDFs and CSV exports.",
        sections=frozenset({"applications"}),
    ),
    Role(
        key="books",
        name="Books Editor",
        description="Adds and updates the books shown on the website (Staff Picks).",
        sections=frozenset({"staff-picks"}),
    ),
    Role(
        key="reservations",
        name="Reservations Officer",
        description="Room and space bookings, the list of bookable spaces, and closure days.",
        sections=frozenset({"reservations", "spaces", "closures"}),
    ),
    Role(
        key="content",
        name="Website Editor",
        description="Events, homepage slides, impact figures and website settings (contact details, hours, homepage text).",
        sections=frozenset({"events", "slides", "impact", "settings"}),
    ),
]

ROLES_BY_NAME = {r.name: r for r in ROLES}
ROLE_CHOICES = [(r.name, r.name) for r in ROLES]


def user_roles(user):
    """The Role objects a user holds (by group membership)."""
    if not user.is_authenticated:
        return []
    names = set(user.groups.values_list("name", flat=True))
    return [r for r in ROLES if r.name in names]


def user_sections(user):
    """Set of dashboard sections the user can open. Cached on the user object per request."""
    cached = getattr(user, "_dashboard_sections", None)
    if cached is not None:
        return cached
    if not (user.is_authenticated and user.is_active and user.is_staff):
        sections = frozenset()
    elif user.is_superuser:
        sections = AllSections()
    else:
        sections = frozenset().union(*(r.sections for r in user_roles(user)))
    user._dashboard_sections = sections
    return sections


class AllSections(frozenset):
    """Superuser access: contains every section name."""

    def __contains__(self, item):
        return True

    def __bool__(self):
        return True


def ensure_role_groups(**kwargs):
    """post_migrate hook: make sure a Group exists for every role."""
    from django.contrib.auth.models import Group

    for role in ROLES:
        Group.objects.get_or_create(name=role.name)
