from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import User, RoleActivationCode
from backend.permissions import Permission, has_permission
from backend.auth import authenticate
from evaluation.models import JuryAssignment
from teams.models import Team
from tournaments.models import Round, Submission, Tournament, TournamentTeamRegistration

class UserRoleTests(APITestCase):
    users_url = reverse('ninja-api:users')

    def test_tournament_permissions_match_role_responsibilities(self):
        admin = User.objects.create_user(
            username='permission-admin', email='permission-admin@example.com', password='StrongPass123!', role='admin', is_active=True,
        )
        organizer = User.objects.create_user(
            username='permission-organizer', email='permission-organizer@example.com', password='StrongPass123!', role='organizer', is_active=True,
        )
        jury = User.objects.create_user(
            username='permission-jury', email='permission-jury@example.com', password='StrongPass123!', role='jury', is_active=True,
        )
        self.assertTrue(has_permission(admin, Permission.CREATE_TOURNAMENT))
        self.assertTrue(has_permission(organizer, Permission.CREATE_TOURNAMENT))
        self.assertFalse(has_permission(jury, Permission.CREATE_TOURNAMENT))

    def test_create_superuser_uses_admin_role(self):
        user = User.objects.create_superuser(username='root', email='r@e.com', password='P')
        self.assertEqual(user.role, 'admin')
        self.assertTrue(user.is_superuser)

    def test_user_list_excludes_superusers(self):
        requester = User.objects.create_user(username='requester', email='req@e.com', password='P', role='team', is_active=True)
        User.objects.create_user(username='team-user', email='t@e.com', password='P', role='team', is_active=True)
        User.objects.create_user(username='super', email='s@e.com', password='P', role='team', is_active=True, is_superuser=True)
        authenticate(self.client, requester)
        response = self.client.get(self.users_url)
        data = response.json()['items']
        usernames = [user['username'] for user in data]
        self.assertIn('team-user', usernames)
        self.assertNotIn('super', usernames)

class UserDetailViewTests(APITestCase):
    def setUp(self):
        self.requester = User.objects.create_user(username='detail-req', email='req@e.com', password='P', is_active=True)
        authenticate(self.client, self.requester)

    def test_authenticated_user_can_fetch_profile(self):
        target = User.objects.create_user(username='target', email='t@e.com', password='P', is_active=True)
        url = reverse('ninja-api:user_detail', kwargs={'pk': target.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_superuser_is_excluded_from_detail(self):
        superuser = User.objects.create_user(username='super', email='s@e.com', password='P', is_active=True, is_superuser=True)
        url = reverse('ninja-api:user_detail', kwargs={'pk': superuser.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_inactive_user_is_excluded_from_detail(self):
        inactive = User.objects.create_user(username='inactive', email='i@e.com', password='P', is_active=False)
        url = reverse('ninja-api:user_detail', kwargs={'pk': inactive.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class AdminRoleConflictTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='role-conflict-admin', email='role-conflict-admin@example.com',
            password='StrongPass123!', role='admin',
        )
        self.target = User.objects.create_user(
            username='role-conflict-target', email='role-conflict-target@example.com',
            password='StrongPass123!', role='team',
        )
        authenticate(self.client, self.admin)
        self.url = reverse('ninja-api:update_admin_user', kwargs={'pk': self.target.id})

    def test_cannot_change_team_user_with_active_registration_to_jury(self):
        team = Team.objects.create(
            name='Registered Team', email='registered@example.com', captain=self.target,
        )
        tournament = Tournament.objects.create(
            name='Active Tournament', description='Active',
            start_date=timezone.now(), end_date=timezone.now() + timezone.timedelta(days=5),
            created_by=self.admin, status=Tournament.STATUS_RUNNING,
        )
        TournamentTeamRegistration.objects.create(tournament=tournament, team=team)

        response = self.client.patch(self.url, {'role': 'jury'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('active tournament registration', response.json()['message'])
        self.target.refresh_from_db()
        self.assertEqual(self.target.role, 'team')

    def test_cannot_change_jury_user_with_pending_assignment_to_team(self):
        self.target.role = 'jury'
        self.target.save(update_fields=['role'])
        now = timezone.now()
        tournament = Tournament.objects.create(
            name='Jury Tournament', description='Active',
            start_date=now, end_date=now + timezone.timedelta(days=5),
            created_by=self.admin,
        )
        round_obj = Round.objects.create(
            tournament=tournament, name='Round 1', start_date=now,
            end_date=now + timezone.timedelta(days=1),
        )
        team = Team.objects.create(
            name='Submission Team', email='submission@example.com', captain=self.admin,
        )
        submission = Submission.objects.create(
            team=team, round=round_obj, github_url='https://github.com/example/repo',
            created_by=self.admin,
        )
        JuryAssignment.objects.create(submission=submission, jury=self.target)

        response = self.client.patch(self.url, {'role': 'team'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('unevaluated assignments', response.json()['message'])
        self.target.refresh_from_db()
        self.assertEqual(self.target.role, 'jury')

@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class RoleRegistrationTests(APITestCase):
    register_url = reverse('ninja-api:register')
    username_availability_url = reverse('ninja-api:username_availability')
    role_codes_url = reverse('ninja-api:role_codes_admin')

    def setUp(self):
        cache.clear()

    def test_username_availability_is_case_insensitive(self):
        User.objects.create_user(username='ExistingUser', email='existing@example.com', password='Pass123!')

        response = self.client.get(self.username_availability_url, {'username': 'existinguser'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['available'])

    def test_username_availability_accepts_unused_name(self):
        response = self.client.get(self.username_availability_url, {'username': 'newuser'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['available'])

    def registration_data(self, **overrides):
        return {
            'username': 'u',
            'email': 'u@e.com',
            'password': 'Pass123!',
            'role': 'team',
            'full_name': 'Test User',
            'phone': '+380501234567',
            'region': 'Київська',
            'school_name': 'Example Secondary School',
            'gender': 'female',
            'school_grade': '10',
            'benefits': ['none'],
            'benefits_other': '',
            'contact_discord': '',
            'contact_telegram': 'test_user',
            'discovery_source': ['Від друзів або однокласників', 'Від батьків'],
            **overrides,
        }

    def test_team_member_registration_does_not_require_code(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(school_name=' Example Secondary School '),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].content_subtype, 'html')
        self.assertIn('Account activation', mail.outbox[0].body)
        self.assertIn('TournamentOS', mail.outbox[0].body)
        user = User.objects.get(username='u')
        self.assertEqual(user.gender, 'female')
        self.assertEqual(user.school_name, 'Example Secondary School')
        self.assertEqual(user.contact_telegram, 'test_user')
        self.assertEqual(user.discovery_source, ['Від друзів або однокласників', 'Від батьків'])

    def test_registration_stores_residence_choice_in_region_field(self):
        region_choice = 'Тимчасово перебуваю не за основним місцем проживання (ВПО)'
        response = self.client.post(
            self.register_url,
            self.registration_data(region=region_choice),
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.get(username='u').city, region_choice)

    def test_registration_requires_at_least_one_social_contact(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(contact_telegram='', contact_discord='  '),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(username='u').exists())

    def test_registration_requires_a_full_school_name(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(school_name='   '),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('school_name', response.json()['details'])
        self.assertFalse(User.objects.filter(username='u').exists())

    def test_registration_trims_email_and_social_contacts(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(email=' u@e.com ', contact_telegram=' test_user '),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username='u')
        self.assertEqual(user.email, 'u@e.com')
        self.assertEqual(user.contact_telegram, 'test_user')

    def test_registration_rejects_invalid_email(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(email='not-an-email'),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.json()['details'])

    def test_registration_rejects_unknown_discovery_source(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(discovery_source=['Unknown source']),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('discovery_source', response.json()['details'])

    def test_restricted_role_registration_requires_activation_code(self):
        response = self.client.post(
            self.register_url,
            self.registration_data(username='j', email='j@e.com', role='jury'),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_restricted_role_registration_consumes_code_once(self):
        code = RoleActivationCode.objects.create(code='CODE', role='jury')
        payload = self.registration_data(username='j1', email='j1@e.com', role='jury', activation_code='CODE')
        response = self.client.post(self.register_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.post(self.register_url, payload.update({'username': 'j2', 'email': 'j2@e.com'}) or payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_role_registration_elevates_to_superuser(self):
        RoleActivationCode.objects.create(code='ADMIN', role='admin')
        response = self.client.post(
            self.register_url,
            self.registration_data(username='a', email='a@e.com', role='admin', activation_code='ADMIN'),
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username='a')
        self.assertTrue(user.is_superuser)

    def test_non_admin_cannot_manage_role_codes(self):
        user = User.objects.create_user(username='u', email='u@e.com', password='P')
        authenticate(self.client, user)
        response = self.client.get(self.role_codes_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
