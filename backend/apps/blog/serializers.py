"""
DRF serializers for blog app.
"""

from rest_framework import serializers
from .models import Post, Category, Tag, Comment
from apps.accounts.serializers import UserListSerializer


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category model."""
    
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'parent', 'children', 'post_count', 'created_at']
        read_only_fields = ['slug', 'post_count', 'created_at']
    
    def get_children(self, obj):
        """Get child categories."""
        if obj.children.exists():
            return CategorySerializer(obj.children.all(), many=True).data
        return []


class TagSerializer(serializers.ModelSerializer):
    """Serializer for Tag model."""
    
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'post_count', 'created_at']
        read_only_fields = ['slug', 'post_count', 'created_at']


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model."""
    
    author = UserListSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'post', 'author', 'parent', 'content',
            'status', 'replies', 'created_at', 'updated_at'
        ]
        read_only_fields = ['author', 'status', 'created_at', 'updated_at']
    
    def get_replies(self, obj):
        """Get comment replies."""
        if obj.replies.filter(status='APPROVED').exists():
            return CommentSerializer(
                obj.replies.filter(status='APPROVED'),
                many=True
            ).data
        return []
    
    def create(self, validated_data):
        """Set author from request user."""
        validated_data['author'] = self.context['request'].user
        
        # Get IP address
        x_forwarded_for = self.context['request'].META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = self.context['request'].META.get('REMOTE_ADDR')
        validated_data['ip_address'] = ip
        
        return super().create(validated_data)


class PostListSerializer(serializers.ModelSerializer):
    """Serializer for Post list view."""
    
    author = UserListSerializer(read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    reading_time = serializers.ReadOnlyField()
    comment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author', 'excerpt', 'thumbnail',
            'featured_image', 'status', 'categories', 'tags',
            'view_count', 'reading_time', 'comment_count',
            'published_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'slug', 'view_count', 'published_at', 'created_at', 'updated_at'
        ]
    
    def get_comment_count(self, obj):
        """Get approved comments count."""
        return obj.comments.filter(status='APPROVED').count()


class PostDetailSerializer(serializers.ModelSerializer):
    """Serializer for Post detail view."""
    
    author = UserListSerializer(read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    reading_time = serializers.ReadOnlyField()
    comments = serializers.SerializerMethodField()
    share_urls = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'author', 'excerpt', 'content',
            'featured_image', 'thumbnail', 'status', 'categories', 'tags',
            'meta_description', 'meta_keywords', 'view_count', 'reading_time',
            'comments', 'share_urls', 'published_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'slug', 'view_count', 'published_at', 'created_at', 'updated_at'
        ]
    
    def get_comments(self, obj):
        """Get top-level approved comments."""
        top_level_comments = obj.comments.filter(
            status='APPROVED',
            parent__isnull=True
        ).select_related('author')
        return CommentSerializer(top_level_comments, many=True).data
    
    def get_share_urls(self, obj):
        """Get social media share URLs."""
        from .utils import generate_share_urls
        return generate_share_urls(obj)


class PostCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating Post."""
    
    category_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'slug', 'excerpt', 'content',
            'featured_image', 'status', 'category_ids', 'tag_ids',
            'meta_description', 'meta_keywords', 'published_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['slug', 'published_at', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Create post with categories and tags."""
        category_ids = validated_data.pop('category_ids', [])
        tag_ids = validated_data.pop('tag_ids', [])
        
        validated_data['author'] = self.context['request'].user
        post = Post.objects.create(**validated_data)
        
        if category_ids:
            post.categories.set(Category.objects.filter(id__in=category_ids))
        if tag_ids:
            post.tags.set(Tag.objects.filter(id__in=tag_ids))
        
        return post
    
    def update(self, instance, validated_data):
        """Update post with categories and tags."""
        category_ids = validated_data.pop('category_ids', None)
        tag_ids = validated_data.pop('tag_ids', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if category_ids is not None:
            instance.categories.set(Category.objects.filter(id__in=category_ids))
        if tag_ids is not None:
            instance.tags.set(Tag.objects.filter(id__in=tag_ids))
        
        return instance
