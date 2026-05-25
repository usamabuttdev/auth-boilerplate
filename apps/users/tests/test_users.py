from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from apps.users.models import UserRole

User = get_user_model()

class UserProfileAndRBACTests(APITestCase):
    """
    Test suite verifying User Profile management and Role-Based Access Controls (RBAC).
    """
    def setUp(self):
        # Setup URLs
        self.profile_url = reverse('user-profile')
        self.admin_users_list_url = reverse('admin-users-list')
        
        # Create standard Member
        self.member_password = 'Password123!'
        self.member = User.objects.create_user(
            email='member@example.com',
            password=self.member_password,
            first_name='Member',
            last_name='User',
            role=UserRole.MEMBER
        )
        
        # Create Admin User
        self.admin_password = 'AdminPassword123!'
        self.admin = User.objects.create_user(
            email='admin@example.com',
            password=self.admin_password,
            first_name='Admin',
            last_name='User',
            role=UserRole.ADMIN
        )

    def _authenticate(self, user):
        """Helper to set Bearer Token credentials on test client."""
        self.client.force_authenticate(user=user)

    # --- Profile Endpoint Tests (users/me/) ---

    def test_get_profile_authenticated(self):
        """Authenticated users can successfully retrieve their profile."""
        self._authenticate(self.member)
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], self.member.email)
        self.assertEqual(response.data['role'], UserRole.MEMBER)

    def test_get_profile_unauthenticated(self):
        """Unauthenticated requests to the profile endpoint are rejected."""
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_profile_success(self):
        """Authenticated users can update their first name and last name."""
        self._authenticate(self.member)
        update_data = {'first_name': 'NewFirst', 'last_name': 'NewLast'}
        response = self.client.put(self.profile_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.member.refresh_from_db()
        self.assertEqual(self.member.first_name, 'NewFirst')
        self.assertEqual(self.member.last_name, 'NewLast')

    def test_update_profile_prevents_role_escalation(self):
        """Standard members cannot escalate their roles via the profile endpoint."""
        self._authenticate(self.member)
        update_data = {'role': UserRole.ADMIN}
        response = self.client.patch(self.profile_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.member.refresh_from_db()
        self.assertEqual(self.member.role, UserRole.MEMBER)  # Remains unchanged

    # --- Role-Based Access Control Tests (admin/users/) ---

    def test_member_cannot_access_admin_crud(self):
        """Standard members are forbidden from accessing admin endpoints."""
        self._authenticate(self.member)
        
        # Test List Users
        response = self.client.get(self.admin_users_list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Test Create User
        create_data = {
            'email': 'new_member@example.com',
            'password': 'StrongPassword123!',
            'first_name': 'New',
            'last_name': 'User',
            'role': UserRole.MEMBER
        }
        response = self.client.post(self.admin_users_list_url, create_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_users(self):
        """Admins can list all users in the system."""
        self._authenticate(self.admin)
        response = self.client.get(self.admin_users_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # We registered member and admin in setUp, so minimum 2 users
        self.assertGreaterEqual(response.data['count'], 2)

    def test_admin_can_create_member_user(self):
        """Admins can create new member accounts."""
        self._authenticate(self.admin)
        create_data = {
            'email': 'created_member@example.com',
            'password': 'StrongPassword123!',
            'first_name': 'Created',
            'last_name': 'Member',
            'role': UserRole.MEMBER
        }
        response = self.client.post(self.admin_users_list_url, create_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['role'], UserRole.MEMBER)
        self.assertFalse(response.data['is_staff'])

    def test_admin_can_create_admin_user(self):
        """Admins can create other administrative accounts, which elevates staff flags."""
        self._authenticate(self.admin)
        create_data = {
            'email': 'created_admin@example.com',
            'password': 'StrongPassword123!',
            'first_name': 'Created',
            'last_name': 'Admin',
            'role': UserRole.ADMIN
        }
        response = self.client.post(self.admin_users_list_url, create_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['role'], UserRole.ADMIN)
        self.assertTrue(response.data['is_staff'])

    def test_admin_can_update_user(self):
        """Admins can update another user's profile details and change their roles."""
        self._authenticate(self.admin)
        detail_url = reverse('admin-users-detail', kwargs={'pk': self.member.pk})
        
        # Upgrade standard member to ADMIN
        update_data = {
            'role': UserRole.ADMIN,
            'first_name': 'UpgradedFirst'
        }
        response = self.client.patch(detail_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        self.member.refresh_from_db()
        self.assertEqual(self.member.role, UserRole.ADMIN)
        self.assertTrue(self.member.is_staff)
        self.assertEqual(self.member.first_name, 'UpgradedFirst')

    def test_admin_can_delete_user(self):
        """Admins can delete any user from the database."""
        self._authenticate(self.admin)
        detail_url = reverse('admin-users-detail', kwargs={'pk': self.member.pk})
        
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=self.member.pk).exists())
