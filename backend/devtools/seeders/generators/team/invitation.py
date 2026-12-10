"""Factory for team invitations."""

from teams.models import TeamInvitation


def make_invitation(*, team, user, invited_by, status: str, responded_at=None):
    """Create or re-point a unique (team, user) invitation."""
    invitation = TeamInvitation.objects.filter(team=team, user=user).first()
    if invitation is None:
        invitation = TeamInvitation(team=team, user=user, invited_by=invited_by)
    invitation.status = status
    invitation.invited_by = invited_by
    invitation.responded_at = responded_at
    invitation.save()
    return invitation
