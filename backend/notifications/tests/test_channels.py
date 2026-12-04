from types import SimpleNamespace

from django.core import mail
from django.test import SimpleTestCase, override_settings

from notifications.channels import EmailChannel


@override_settings(
    DEFAULT_FROM_EMAIL='notifications@example.com',
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
)
class EmailChannelTests(SimpleTestCase):
    def setUp(self):
        mail.outbox.clear()
        self.recipient = SimpleNamespace(id=42, email='user@example.com')

    @override_settings(FRONTEND_URL='https://itturik.duckdns.org/')
    def test_email_links_use_frontend_url(self):
        EmailChannel().send(
            recipient=self.recipient,
            title='Team update',
            message='Your team changed.',
            event_type='team_member_left',
        )

        html = mail.outbox[0].alternatives[0][0]
        self.assertIn('href="https://itturik.duckdns.org/teams"', html)
        self.assertIn('href="https://itturik.duckdns.org/profile/notifications"', html)
        self.assertNotIn('localhost', html)

    @override_settings(FRONTEND_URL='https://itturik.duckdns.org')
    def test_email_uses_exact_target_without_exposing_marker(self):
        EmailChannel().send(
            recipient=self.recipient,
            title='Round evaluated',
            message='Round "Final" has been evaluated. [target:round:8:3]',
            event_type='tournament_round_evaluated',
        )

        html = mail.outbox[0].alternatives[0][0]
        self.assertIn(
            'href="https://itturik.duckdns.org/tournaments/3?section=rounds&amp;highlightElem=tournament-round-8"',
            html,
        )
        self.assertNotIn('[target:', mail.outbox[0].body)
        self.assertNotIn('[target:', html)

    @override_settings(FRONTEND_URL='')
    def test_email_is_skipped_with_warning_when_frontend_url_is_empty(self):
        with self.assertLogs('notifications.channels', level='WARNING') as logs:
            EmailChannel().send(
                recipient=self.recipient,
                title='Team update',
                message='Your team changed.',
                event_type='team_member_left',
            )

        self.assertIn('FRONTEND_URL is empty', logs.output[0])
        self.assertEqual(mail.outbox, [])
