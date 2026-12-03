from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from accounts.models import User
from backend.auth import authenticate

class AccountsApiAdvancedTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user('acc_admin', 'a@e.com', 'pass', role='admin', is_staff=False)
        self.user1 = User.objects.create_user('acc_user1', 'u1@e.com', 'pass', full_name='User One')
        self.user2 = User.objects.create_user('acc_user2', 'u2@e.com', 'pass', full_name='User Two')

    # 15 tests
    def test_list_users_admin(self):
        url = reverse('ninja-api:users')
        authenticate(self.client, self.admin)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertGreaterEqual(len(data['items']), 2)

    def test_list_users_authenticated(self):
        url = reverse('ninja-api:users')
        authenticate(self.client, self.user1)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_non_admin_user_list_omits_private_fields_and_does_not_search_email(self):
        self.user2.city = 'Budapest'
        self.user2.save(update_fields=['city'])
        url = reverse('ninja-api:users')
        authenticate(self.client, self.user1)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        item = next(item for item in response.json()['items'] if item['id'] == self.user2.id)
        self.assertEqual(item['username'], self.user2.username)
        self.assertNotIn('email', item)
        self.assertEqual(item['full_name'], self.user2.full_name)
        self.assertNotIn('city', item)

        email_search = self.client.get(url, {'search': self.user2.email})
        self.assertEqual(email_search.status_code, status.HTTP_200_OK)
        self.assertEqual(email_search.json()['items'], [])

    def test_admin_user_list_can_search_email_and_sees_email(self):
        url = reverse('ninja-api:users')
        authenticate(self.client, self.admin)

        response = self.client.get(url, {'search': self.user2.email})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['items'][0]['email'], self.user2.email)

    def test_non_admin_get_user_omits_private_fields_for_other_user(self):
        self.user2.phone = '+36123456789'
        self.user2.city = 'Budapest'
        self.user2.save(update_fields=['phone', 'city'])
        authenticate(self.client, self.user1)

        response = self.client.get(reverse('ninja-api:user_detail', kwargs={'pk': self.user2.id}))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertEqual(data['id'], self.user2.id)
        self.assertEqual(data['username'], self.user2.username)
        self.assertNotIn('email', data)
        self.assertEqual(data['full_name'], self.user2.full_name)
        self.assertNotIn('phone', data)
        self.assertNotIn('city', data)

    def test_user_can_get_own_private_profile_fields(self):
        self.user1.phone = '+36123456789'
        self.user1.save(update_fields=['phone'])
        authenticate(self.client, self.user1)

        response = self.client.get(reverse('ninja-api:user_detail', kwargs={'pk': self.user1.id}))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['email'], self.user1.email)
        self.assertEqual(response.json()['phone'], self.user1.phone)

    def test_list_users_anonymous_forbidden(self):
        url = reverse('ninja-api:users')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_retrieve_user_admin(self):
        self.user1.phone = '+36123456789'
        self.user1.save(update_fields=['phone'])
        url = reverse('ninja-api:user_detail', kwargs={'pk': self.user1.id})
        authenticate(self.client, self.admin)
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(data['username'], 'acc_user1')
        self.assertEqual(data['email'], self.user1.email)
        self.assertEqual(data['phone'], self.user1.phone)

    def test_retrieve_user_authenticated(self):
        url = reverse('ninja-api:user_detail', kwargs={'pk': self.user2.id})
        authenticate(self.client, self.user1)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_retrieve_user_anonymous_forbidden(self):
        url = reverse('ninja-api:user_detail', kwargs={'pk': self.user1.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_search_users(self):
        url = reverse('ninja-api:users') + '?search=acc_user1'
        authenticate(self.client, self.user2)
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(len(data['items']), 1)
        self.assertEqual(data['items'][0]['username'], 'acc_user1')

    def test_search_users_not_found(self):
        url = reverse('ninja-api:users') + '?search=nobody'
        authenticate(self.client, self.user2)
        response = self.client.get(url)
        data = response.json()
        self.assertEqual(len(data['items']), 0)

    def test_create_user_endpoint_not_allowed(self):
        # Creating user usually done via registration endpoint, not user-list
        url = reverse('ninja-api:users')
        authenticate(self.client, self.admin)
        response = self.client.post(url, {'username': 'u3', 'password': 'p'})
        # Should be forbidden or method not allowed on user list if Djoser handles it
        self.assertIn(response.status_code, [status.HTTP_405_METHOD_NOT_ALLOWED, status.HTTP_403_FORBIDDEN])
