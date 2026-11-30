from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User
from backend.auth import authenticate
from teams.models import Team
from tournaments.models import Tournament, TournamentTeamRegistration


def valid_png_bytes():
    image = BytesIO()
    Image.new('RGB', (1, 1), color='red').save(image, format='PNG')
    return image.getvalue()


class ProfileTests(APITestCase):
    profile_url = reverse('ninja-api:profile')
    profile_avatar_url = reverse('ninja-api:profile_avatar')

    def test_profile_update_completes_onboarding(self):
        user = User.objects.create_user(
            username='googleuser',
            email='googleuser@example.com',
            password='StrongPass123!',
            needs_onboarding=True,
        )
        authenticate(self.client, user)
        response = self.client.patch(
            self.profile_url,
            {
                'username': 'updatedgoogleuser',
                'role': 'team',
                'full_name': 'Updated Name',
                'phone': '+380991112233',
                'city': 'Kyiv',
            },
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertFalse(user.needs_onboarding)

    def test_profile_update_requires_password_for_google_onboarding(self):
        user = User.objects.create(username='no-pass', email='n@e.com', needs_onboarding=True, is_active=True)
        user.set_unusable_password()
        user.save()
        authenticate(self.client, user)
        response = self.client.patch(
            self.profile_url,
            {
                'full_name': 'X',
            },
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_profile_update_sets_password_for_google_onboarding(self):
        user = User.objects.create(
            username='set-pass',
            email='s@e.com',
            needs_onboarding=True,
            is_active=True,
            role='team',
        )
        user.set_unusable_password()
        user.save()

        authenticate(self.client, user)

        response = self.client.patch(
            self.profile_url,
            {
                'password': 'Pass123!',
                'full_name': 'Google User',
                'phone': '+380991112233',
                'city': 'Kyiv',
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        user.refresh_from_db()
        self.assertTrue(user.check_password('Pass123!'))
        self.assertFalse(user.needs_onboarding)

    def test_profile_delete_deactivates_and_anonymizes_user_without_deleting_team(self):
        user = User.objects.create_user(username='delete-me', email='delete-me@example.com', password='StrongPass123!')
        team = Team.objects.create(
            name='Delete Account Team',
            email='team@example.com',
            captain=user,
        )
        authenticate(self.client, user)
        response = self.client.delete(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        user.refresh_from_db()
        team.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertEqual(user.username, f'deleted-user-{user.pk}')
        self.assertEqual(user.email, f'deleted-user-{user.pk}@deleted.invalid')
        self.assertEqual(user.full_name, 'Deleted user')
        self.assertEqual(team.captain_id, user.pk)

    def test_team_captain_cannot_delete_account_during_active_tournament(self):
        captain = User.objects.create_user(
            username='active-captain',
            email='active-captain@example.com',
            password='StrongPass123!',
        )
        team = Team.objects.create(
            name='Active Tournament Team',
            email='active-team@example.com',
            captain=captain,
        )
        tournament = Tournament.objects.create(
            name='Active Tournament',
            description='Active tournament for account deletion test.',
            start_date=timezone.now(),
            end_date=timezone.now() + timezone.timedelta(days=10),
            status=Tournament.STATUS_RUNNING,
        )
        TournamentTeamRegistration.objects.create(tournament=tournament, team=team)
        authenticate(self.client, captain)

        response = self.client.delete(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('captain a team in an active tournament', response.json()['message'])
        captain.refresh_from_db()
        self.assertTrue(captain.is_active)
        self.assertTrue(Team.objects.filter(pk=team.pk).exists())

    def test_last_active_admin_cannot_delete_account(self):
        admin = User.objects.create_user(
            username='last-admin',
            email='last-admin@example.com',
            password='StrongPass123!',
            role='admin',
            is_staff=True,
            is_superuser=True,
        )
        authenticate(self.client, admin)

        response = self.client.delete(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('last active platform administrator', response.json()['message'])
        admin.refresh_from_db()
        self.assertTrue(admin.is_active)

    def test_profile_avatar_upload_updates_avatar(self):
        user = User.objects.create_user(username='avatar-user', email='avatar-user@example.com', password='StrongPass123!')
        authenticate(self.client, user)
        avatar = SimpleUploadedFile('avatar.png', valid_png_bytes(), content_type='image/png')
        response = self.client.patch(self.profile_avatar_url, {'avatar': avatar}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(bool(user.avatar))

    def test_profile_avatar_delete_removes_avatar(self):
        user = User.objects.create_user(username='avatar-remove-user', email='a@e.com', password='P')
        user.avatar = SimpleUploadedFile('avatar.png', valid_png_bytes(), content_type='image/png')
        user.save()
        authenticate(self.client, user)
        response = self.client.delete(self.profile_avatar_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        user.refresh_from_db()
        self.assertFalse(bool(user.avatar))
