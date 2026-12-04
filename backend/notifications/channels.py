import abc
import logging
import re

from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

from .models import Notification
from .realtime import emit_notification_created, emit_unread_count_updated

logger = logging.getLogger(__name__)

# Map raw event_type keys to human-readable labels for the email badge
EVENT_TYPE_LABELS = {
    'team_invitation_received': 'Team Invitation',
    'team_invitation_accepted': 'Invitation Accepted',
    'team_invitation_declined': 'Invitation Declined',
    'team_join_request_received': 'Join Request',
    'team_join_request_accepted': 'Join Request Approved',
    'team_join_request_declined': 'Join Request Declined',
    'team_member_removed': 'Membership Update',
    'team_member_left': 'Membership Update',
    'news_published': 'News',
    'tournament_team_registered': 'Tournament',
    'tournament_team_unregistered': 'Tournament',
    'tournament_team_disqualified': 'Tournament',
    'tournament_team_reactivated': 'Tournament',
    'tournament_round_started': 'Tournament',
    'tournament_round_submissions_closed': 'Tournament',
    'tournament_round_evaluated': 'Tournament',
    'tournament_finished': 'Tournament',
    'jury_assignment_received': 'Evaluation',
}

# Events that go to /teams (general) — cannot link to a specific team
_GENERAL_TEAMS_EVENTS = {
    'team_invitation_received',   # recipient hasn't joined yet
}

# Button labels per event
EVENT_ACTION_LABELS = {
    'team_invitation_received':   'View Invitation',
    'team_invitation_accepted':   'View Member',
    'team_invitation_declined':   'View Invitation',
    'team_join_request_received': 'View Team',
    'team_join_request_accepted': 'View Team',
    'team_join_request_declined': 'View Team',
    'team_member_removed':        'View User',
    'team_member_left':           'View User',
    'news_published':             'View News',
    'tournament_team_registered': 'View Team',
    'tournament_team_unregistered': 'View Team',
    'tournament_team_disqualified': 'View Team',
    'tournament_team_reactivated': 'View Team',
    'tournament_round_started': 'View Round',
    'tournament_round_submissions_closed': 'View Round',
    'tournament_round_evaluated': 'View Round',
    'tournament_finished': 'View Final Round',
    'jury_assignment_received': 'View Submission',
}


def _get_action(event_type: str, message: str) -> tuple[str, str]:
    """Return (label, path) for the CTA button."""
    label = EVENT_ACTION_LABELS.get(event_type, 'Open Platform')
    target = re.search(r'\[target:([a-z_]+):(\d+)(?::(\d+))?\]', message)
    if target:
        target_type, target_id, parent_id = target.groups()
        if event_type == 'team_invitation_received' and target_type == 'invitation':
            return label, f'/teams?tab=invitations&highlightElem=team-invitation-{target_id}'
        if event_type == 'team_invitation_accepted' and target_type == 'user' and parent_id:
            return label, f'/teams/{parent_id}?tab=members&highlightElem=team-member-{target_id}'
        if event_type == 'team_invitation_declined' and target_type == 'invitation' and parent_id:
            return label, f'/teams/{parent_id}?tab=members&highlightElem=team-invitation-{target_id}'
        if event_type in {'team_join_request_received', 'team_join_request_accepted'} and target_type == 'team':
            return label, f'/teams/{target_id}?tab=members&highlightElem=team-members-workspace-{target_id}'
        if event_type == 'team_join_request_declined' and target_type == 'team':
            return label, f'/teams/{target_id}'
        if event_type in {'team_member_removed', 'team_member_left'} and target_type == 'user':
            return label, f'/users/{target_id}'
        if event_type == 'news_published' and target_type == 'news':
            return label, f'/news#news-{target_id}'
        if event_type == 'tournament_team_unregistered' and target_type == 'team':
            return label, f'/teams/{target_id}'
        if (
            event_type in {
                'tournament_team_registered',
                'tournament_team_disqualified',
                'tournament_team_reactivated',
            }
            and target_type == 'tournament_team'
            and parent_id
        ):
            return label, (
                f'/tournaments/{parent_id}?section=information'
                f'&highlightElem=tournament-team-{target_id}'
            )
        if (
            event_type in {
                'tournament_round_started',
                'tournament_round_submissions_closed',
                'tournament_round_evaluated',
                'tournament_finished',
            }
            and target_type == 'round'
            and parent_id
        ):
            return label, (
                f'/tournaments/{parent_id}?section=rounds'
                f'&highlightElem=tournament-round-{target_id}'
            )
        if event_type == 'jury_assignment_received' and target_type == 'submission':
            return label, (
                f'/evaluation?submission_id={target_id}'
                f'&highlightElem=jury-assignment-{target_id}'
            )

    if event_type in _GENERAL_TEAMS_EVENTS:
        return label, '/teams'
    if event_type == 'news_published':
        return label, '/news'
    if event_type.startswith('tournament_') or event_type == 'jury_assignment_received':
        return label, '/tournaments'

    # Try to extract team_id from [team:id:name:visibility] tag
    match = re.search(r'\[team:(\d+):', message)
    if match:
        return label, f'/teams/{match.group(1)}'

    return label, '/news' if event_type == 'news_published' else '/teams'


def _strip_notification_tags(text: str) -> str:
    """Convert [user:id:name] and [team:id:name:visibility] tags to plain names."""
    text = re.sub(r'\s*\[target:[a-z_]+:\d+(?::\d+)?\]\s*$', '', text)
    text = re.sub(r'\[user:\d+:(.+?)\]', r'\1', text)
    text = re.sub(r'\[team:\d+:(.+?)(?::(?:public|private))?\]', r'\1', text)
    text = re.sub(r'\[news:\d+:(.+?)\]', r'\1', text)
    return text


class NotificationChannel(abc.ABC):
    """Abstract base class for notification delivery channels."""

    @abc.abstractmethod
    def send(self, *, recipient, title, message, event_type, email_subject=None):
        """
        Deliver a notification to *recipient*.

        Args:
            recipient:     User instance.
            title:         Short notification title.
            message:       Full notification body.
            event_type:    Event key from config.EVENTS.
            email_subject: Optional subject override for email channel.
        """


class SystemChannel(NotificationChannel):
    """Saves a Notification record in the database (in-site notification)."""

    def send(self, *, recipient, title, message, event_type, email_subject=None):
        notification = Notification.objects.create(
            recipient=recipient,
            event_type=event_type,
            title=title,
            message=message,
        )
        emit_notification_created(notification)
        unread_count = Notification.objects.filter(recipient=recipient, is_read=False).count()
        emit_unread_count_updated(recipient.id, unread_count)


class EmailChannel(NotificationChannel):
    """Sends a rich HTML email to the recipient via Django's email backend."""

    def send(self, *, recipient, title, message, event_type, email_subject=None):
        email = getattr(recipient, 'email', None)
        if not email:
            logger.warning(
                'EmailChannel: user %s has no email, skipping %s',
                recipient.id,
                event_type,
            )
            return

        site_url = settings.FRONTEND_URL.strip().rstrip('/')
        if not site_url:
            logger.warning(
                'EmailChannel: FRONTEND_URL is empty; skipping %s email for user %s',
                event_type,
                recipient.id,
            )
            return

        action_label, action_path = _get_action(event_type, message)

        plain_message = _strip_notification_tags(message)

        context = {
            'subject': email_subject or title,
            'title': title,
            'message': plain_message,
            'event_type_label': EVENT_TYPE_LABELS.get(event_type, event_type.replace('_', ' ').title()),
            'action_url': f'{site_url}{action_path}',
            'action_label': action_label,
            'unsubscribe_url': f'{site_url}/profile/notifications',
        }

        html_message = render_to_string('notifications/email_notification.html', context)

        subject = email_subject or title
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False,
            )
        except Exception:
            logger.exception(
                'EmailChannel: failed to send %s to user %s (%s)',
                event_type,
                recipient.id,
                email,
            )


# Channel registry — maps channel name → class.
CHANNEL_REGISTRY = {
    'system': SystemChannel,
    'email': EmailChannel,
}
