"""
Tests for blog app.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from apps.blog.models import Post, Category, Tag, Comment

User = get_user_model()


class PostModelTestCase(TestCase):
    """Tests for Post model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            email='author@example.com',
            password='testpass123',
            role=User.Role.AUTHOR
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='This is test content.',
            author=self.user,
            status='DRAFT'
        )
    
    def test_post_creation(self):
        """Test post can be created."""
        self.assertEqual(self.post.title, 'Test Post')
        self.assertEqual(self.post.author, self.user)
    
    def test_slug_auto_generation(self):
        """Test slug is auto-generated from title."""
        self.assertEqual(self.post.slug, 'test-post')
    
    def test_is_published_property(self):
        """Test is_published property."""
        self.assertFalse(self.post.is_published)
        self.post.status = 'PUBLISHED'
        self.assertTrue(self.post.is_published)


class PostAPITestCase(APITestCase):
    """Tests for Post API endpoints."""
    
    def setUp(self):
        """Set up test client and data."""
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='author@example.com',
            password='testpass123',
            role=User.Role.AUTHOR
        )
        self.client.force_authenticate(user=self.user)
        
        self.post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.user,
            status='PUBLISHED'
        )
        
        self.list_url = '/api/posts/'
        self.detail_url = f'/api/posts/{self.post.slug}/'
    
    def test_get_post_list(self):
        """Test retrieving post list."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_get_post_detail(self):
        """Test retrieving single post."""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Test Post')
    
    def test_create_post(self):
        """Test creating a new post."""
        data = {
            'title': 'New Post',
            'content': 'New content',
            'status': 'DRAFT'
        }
        
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Post.objects.filter(title='New Post').exists())
    
    def test_search_posts(self):
        """Test post search functionality."""
        search_url = f'{self.list_url}search/?q=Test'
        response = self.client.get(search_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class CommentModelTestCase(TestCase):
    """Tests for Comment model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            email='commenter@example.com',
            password='testpass123'
        )
        self.author = User.objects.create_user(
            email='author@example.com',
            password='testpass123',
            role=User.Role.AUTHOR
        )
        self.post = Post.objects.create(
            title='Test Post',
            content='Test content',
            author=self.author,
            status='PUBLISHED'
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='Great post!',
            status='APPROVED'
        )
    
    def test_comment_creation(self):
        """Test comment can be created."""
        self.assertEqual(self.comment.content, 'Great post!')
        self.assertEqual(self.comment.post, self.post)
    
    def test_is_approved_property(self):
        """Test is_approved property."""
        self.assertTrue(self.comment.is_approved)
        self.comment.status = 'PENDING'
        self.assertFalse(self.comment.is_approved)
