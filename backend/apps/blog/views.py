"""
ViewSets for blog app API.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Count, Q
from django.core.cache import cache

from .models import Post, Category, Tag, Comment
from .serializers import (
    PostListSerializer,
    PostDetailSerializer,
    PostCreateUpdateSerializer,
    CategorySerializer,
    TagSerializer,
    CommentSerializer
)
from .filters import PostFilter, CommentFilter
from apps.accounts.permissions import IsAuthor, IsOwnerOrReadOnly, IsAdmin
from .search import search_posts


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for Category model."""
    
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    
    def get_permissions(self):
        """Read-only for non-admin users."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]
    
    @action(detail=True, methods=['get'])
    def posts(self, request, slug=None):
        """Get posts in this category."""
        category = self.get_object()
        posts = Post.objects.filter(
            categories=category,
            status='PUBLISHED'
        ).order_by('-published_at')
        
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)


class TagViewSet(viewsets.ModelViewSet):
    """ViewSet for Tag model."""
    
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    lookup_field = 'slug'
    
    def get_permissions(self):
        """Read-only for non-admin users."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]
    
    @action(detail=True, methods=['get'])
    def posts(self, request, slug=None):
        """Get posts with this tag."""
        tag = self.get_object()
        posts = Post.objects.filter(
            tags=tag,
            status='PUBLISHED'
        ).order_by('-published_at')
        
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending tags (most used)."""
        trending_tags = Tag.objects.filter(
            post_count__gt=0
        ).order_by('-post_count')[:10]
        
        serializer = self.serializer_class(trending_tags, many=True)
        return Response(serializer.data)


class PostViewSet(viewsets.ModelViewSet):
    """ViewSet for Post model."""
    
    queryset = Post.objects.all().select_related('author').prefetch_related('categories', 'tags')
    lookup_field = 'slug'
    filterset_class = PostFilter
    search_fields = ['title', 'content', 'excerpt']
    ordering_fields = ['published_at', 'created_at', 'view_count', 'title']
    ordering = ['-published_at']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'list':
            return PostListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return PostCreateUpdateSerializer
        return PostDetailSerializer
    
    def get_permissions(self):
        """Set permissions based on action."""
        if self.action in ['create']:
            return [IsAuthenticated(), IsAuthor()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return [IsAuthenticatedOrReadOnly()]
    
    def get_queryset(self):
        """Filter queryset based on user permissions."""
        queryset = super().get_queryset()
        
        # Non-authenticated or regular users see only published posts
        if not self.request.user.is_authenticated:
            return queryset.filter(status='PUBLISHED')
        
        # Authors see their own posts + published posts
        if not self.request.user.is_admin:
            return queryset.filter(
                Q(status='PUBLISHED') | Q(author=self.request.user)
            )
        
        # Admins see everything
        return queryset
    
    def retrieve(self, request, *args, **kwargs):
        """Increment view count on retrieve."""
        instance = self.get_object()
        
        # Increment view count
        Post.objects.filter(pk=instance.pk).update(view_count=instance.view_count + 1)
        instance.refresh_from_db()
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsAuthor])
    def publish(self, request, slug=None):
        """Publish a draft post."""
        post = self.get_object()
        
        if post.author != request.user and not request.user.is_admin:
            return Response(
                {'error': 'You do not have permission to publish this post.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if post.status == 'PUBLISHED':
            return Response(
                {'error': 'Post is already published.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        post.status = 'PUBLISHED'
        post.published_at = timezone.now()
        post.save()
        
        return Response({
            'message': 'Post published successfully.',
            'post': PostDetailSerializer(post).data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsOwnerOrReadOnly])
    def unpublish(self, request, slug=None):
        """Unpublish a post (set to draft)."""
        post = self.get_object()
        
        if post.author != request.user and not request.user.is_admin:
            return Response(
                {'error': 'You do not have permission to unpublish this post.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        post.status = 'DRAFT'
        post.save()
        
        return Response({
            'message': 'Post unpublished successfully.',
            'post': PostDetailSerializer(post).data
        })
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured posts (most viewed published posts)."""
        cache_key = 'featured_posts'
        featured = cache.get(cache_key)
        
        if not featured:
            featured = Post.objects.filter(
                status='PUBLISHED'
            ).order_by('-view_count', '-published_at')[:5]
            
            cache.set(cache_key, featured, 60 * 15)  # Cache for 15 minutes
        
        serializer = PostListSerializer(featured, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search posts using full-text search."""
        query = request.query_params.get('q', '')
        
        if not query:
            return Response(
                {'error': 'Please provide a search query.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        results = search_posts(query)
        
        page = self.paginate_queryset(results)
        if page is not None:
            serializer = PostListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = PostListSerializer(results, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_posts(self, request):
        """Get current user's posts."""
        posts = Post.objects.filter(author=request.user).order_by('-created_at')
        
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = PostListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = PostListSerializer(posts, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet for Comment model."""
    
    queryset = Comment.objects.all().select_related('author', 'post')
    serializer_class = CommentSerializer
    filterset_class = CommentFilter
    ordering = ['created_at']
    
    def get_permissions(self):
        """Set permissions based on action."""
        if self.action in ['create']:
            return [IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        elif self.action in ['approve', 'reject']:
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]
    
    def get_queryset(self):
        """Filter comments based on user permissions."""
        queryset = super().get_queryset()
        
        # Admin sees all comments
        if self.request.user.is_authenticated and self.request.user.is_admin:
            return queryset
        
        # Authors see approved comments + their own comments
        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(status='APPROVED') | Q(author=self.request.user)
            )
        
        # Anonymous users see only approved comments
        return queryset.filter(status='APPROVED')
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsAdmin])
    def approve(self, request, pk=None):
        """Approve a pending comment."""
        comment = self.get_object()
        comment.status = 'APPROVED'
        comment.save()
        
        return Response({
            'message': 'Comment approved successfully.',
            'comment': CommentSerializer(comment).data
        })
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsAdmin])
    def reject(self, request, pk=None):
        """Reject a pending comment."""
        comment = self.get_object()
        comment.status = 'REJECTED'
        comment.save()
        
        return Response({
            'message': 'Comment rejected successfully.',
            'comment': CommentSerializer(comment).data
        })
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated, IsAdmin])
    def pending(self, request):
        """Get all pending comments for moderation."""
        pending_comments = Comment.objects.filter(
            status='PENDING'
        ).select_related('author', 'post')
        
        serializer = self.serializer_class(pending_comments, many=True)
        return Response(serializer.data)
