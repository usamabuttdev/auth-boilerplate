from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from apps.users.models import UserRole

User = get_user_model()

class AuthenticationTests(APITestCase):
    """
    Test suite for public self-registration and JWT-based authentication.
    """
    def setUp(self):
        self.register_url = reverse('auth-register')
        self.token_obtain_url = reverse('token-obtain-pair')
        self.token_refresh_url = reverse('token-refresh')
        self.user_data = {
            'email': 'member@example.com',
            'password': 'StrongPassword123!',
            'first_name': 'John',
            'last_name': 'Doe'
        }

    def test_public_registration_success(self):
        """Standard members can self-register using the registration endpoint."""
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        
        user = User.objects.get()
        self.assertEqual(user.email, self.user_data['email'])
        self.assertEqual(user.role, UserRole.MEMBER)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_public_registration_missing_fields(self):
        """Registration fails if mandatory names are omitted."""
        incomplete_data = {'email': 'member@example.com', 'password': 'StrongPassword123!'}
        response = self.client.post(self.register_url, incomplete_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('first_name', response.data)
        self.assertIn('last_name', response.data)

    def test_public_registration_duplicate_email(self):
        """Registration prevents duplicate email registrations."""
        self.client.post(self.register_url, self.user_data, format='json')
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_public_registration_weak_password(self):
        """Registration enforces standard password security validators."""
        self.user_data['password'] = 'short'
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data)

    def test_token_obtain_success(self):
        """Active users can login and receive JWT tokens."""
        User.objects.create_user(**self.user_data)
        
        login_data = {
            'email': self.user_data['email'],
            'password': self.user_data['password']
        }
        response = self.client.post(self.token_obtain_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_token_obtain_invalid_credentials(self):
        """Authentication fails with incorrect password."""
        User.objects.create_user(**self.user_data)
        
        login_data = {
            'email': self.user_data['email'],
            'password': 'WrongPassword!'
        }
        response = self.client.post(self.token_obtain_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh(self):
        """Access tokens can be refreshed using a valid refresh token."""
        User.objects.create_user(**self.user_data)
        
        login_data = {
            'email': self.user_data['email'],
            'password': self.user_data['password']
        }
        login_response = self.client.post(self.token_obtain_url, login_data, format='json')
        refresh_token = login_response.data['refresh']
        
        refresh_data = {'refresh': refresh_token}
        response = self.client.post(self.token_refresh_url, refresh_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
