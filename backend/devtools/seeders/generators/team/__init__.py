"""Factories and membership helpers for seeded teams."""

from teams.models import Team, TeamMember

from ...rng import Rng
from ..registry import generate_fields


def make_team(
    *,
    rng: Rng,
    name: str,
    email: str,
    captain,
    is_public: bool = True,
    organization: str | None = None,
    age_category: str | None = None,
    contact_telegram: str | None = None,
    contact_discord: str | None = None,
):
    values = generate_fields(Team, rng, disabled=rng.disabled_generators)
    values.update({'email': email, 'captain': captain, 'is_public': is_public})
    for field, value in (
        ('organization', organization),
        ('age_category', age_category),
        ('contact_telegram', contact_telegram),
        ('contact_discord', contact_discord),
    ):
        if value is not None:
            values[field] = value

    team, _ = Team.objects.get_or_create(name=name, defaults=values)
    changed_fields = []
    for field, value in values.items():
        if field == 'captain':
            field, value = 'captain_id', captain.id
        if getattr(team, field) != value:
            setattr(team, field, value)
            changed_fields.append(field)
    if changed_fields:
        team.save(update_fields=changed_fields)

    add_member(team, captain)
    return team


def add_member(team, user) -> TeamMember:
    member, _ = TeamMember.objects.get_or_create(team=team, user=user)
    return member


def participant_ids(team) -> set[int]:
    """Mirror tournaments.services.get_team_participant_ids."""
    ids = set(TeamMember.objects.filter(team=team).values_list('user_id', flat=True))
    ids.add(team.captain_id)
    return ids
