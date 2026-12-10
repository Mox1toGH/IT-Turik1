"""Factory for team join requests."""

from teams.models import TeamJoinRequest


def make_join_request(*, team, user, status: str, reviewed_by=None, reviewed_at=None):
    """Create or re-point a unique (team, user) join request."""
    join_request = TeamJoinRequest.objects.filter(team=team, user=user).first()
    if join_request is None:
        join_request = TeamJoinRequest(team=team, user=user)
    join_request.status = status
    join_request.reviewed_by = reviewed_by
    join_request.reviewed_at = reviewed_at
    join_request.save()
    return join_request
