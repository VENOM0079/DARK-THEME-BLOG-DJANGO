"""
Tests for accounts app.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status

User = get_user_model()


class UserModelTestCase(TestCase):
    """Tests for User model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
    
    def test_user_creation(self):
        """Test user can be created."""
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertTrue(self.user.check_password('testpass123'))
    
    def test_user_full_name(self):
        """Test get_full_name method."""
        self.assertEqual(self.user.get_full_name(), 'Test User')
    
    def test_user_role_default(self):
        """Test default role is READER."""
        self.assertEqual(self.user.role, User.Role.READER)
    
    def test_is_author_property(self):
        """Test is_author property."""
        self.assertFalse(self.user.is_author)
        self.user.role = User.Role.AUTHOR
        self.assertTrue(self.user.is_author)


class UserAPITestCase(APITestCase):
    """Tests for User API endpoints."""
    
    def setUp(self):
        """Set up test client and data."""
        self.client = APIClient()
        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'
    
    def test_user_registration(self):
        """Test user registration endpoint."""
        data = {
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'password_confirm': 'newpass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'READER'
        }
        
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())
    
    def test_user_login(self):
        """Test user login endpoint."""
        # Create user first
        user = User.objects.create_user(
            email='login@example.com',
            password='loginpass123'
        )
        
        data = {
            'email': 'login@example.com',
            'password': 'loginpass123'
        }
        
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
