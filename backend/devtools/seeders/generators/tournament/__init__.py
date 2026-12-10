"""Factory for seeded tournaments."""

from tournaments.models import Tournament


def make_tournament(
    *,
    name: str,
    description: str,
    start_date,
    end_date,
    status: str,
    created_by,
    max_teams=None,
    min_team_members=None,
):
    tournament, _ = Tournament.objects.get_or_create(
        name=name,
        defaults={
            'description': description,
            'start_date': start_date,
            'end_date': end_date,
            'status': status,
            'created_by': created_by,
            'max_teams': max_teams,
            'min_team_members': min_team_members,
        },
    )
    changed = False
    for field, value in (
        ('description', description),
        ('start_date', start_date),
        ('end_date', end_date),
        ('status', status),
        ('created_by_id', getattr(created_by, 'id', None)),
        ('max_teams', max_teams),
        ('min_team_members', min_team_members),
    ):
        if getattr(tournament, field) != value:
            setattr(tournament, field, value)
            changed = True
    if changed:
        tournament.full_clean(exclude=['banner', 'created_at', 'updated_at'])
        tournament.save()
    return tournament
