"""Factory for tournament team registrations."""

from tournaments.models import TournamentTeamRegistration


def make_registration(
    *, tournament, team, created_by=None, is_active: bool = True,
    is_disqualified: bool = False, disqualification_reason=None,
):
    registration = TournamentTeamRegistration.objects.filter(
        tournament=tournament,
        team=team,
    ).first()
    if registration is None:
        registration = TournamentTeamRegistration(tournament=tournament, team=team)
    registration.created_by = created_by or team.captain
    registration.is_active = is_active
    registration.is_disqualified = is_disqualified
    registration.disqualification_reason = disqualification_reason
    registration.save()
    return registration
