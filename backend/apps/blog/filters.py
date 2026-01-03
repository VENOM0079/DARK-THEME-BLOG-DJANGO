"""
Django filters for blog app.
"""

import django_filters
from .models import Post, Comment


class PostFilter(django_filters.FilterSet):
    """Filter for Post queryset."""
    
    title = django_filters.CharFilter(lookup_expr='icontains')
    author = django_filters.NumberFilter(field_name='author__id')
    author_email = django_filters.CharFilter(field_name='author__email', lookup_expr='iexact')
    category = django_filters.NumberFilter(field_name='categories__id')
    category_slug = django_filters.CharFilter(field_name='categories__slug')
    tag = django_filters.NumberFilter(field_name='tags__id')
    tag_slug = django_filters.CharFilter(field_name='tags__slug')
    status = django_filters.ChoiceFilter(choices=Post.Status.choices)
    published_after = django_filters.DateTimeFilter(field_name='published_at', lookup_expr='gte')
    published_before = django_filters.DateTimeFilter(field_name='published_at', lookup_expr='lte')
    
    class Meta:
        model = Post
        fields = ['status', 'author', 'category', 'tag']


class CommentFilter(django_filters.FilterSet):
    """Filter for Comment queryset."""
    
    post = django_filters.NumberFilter(field_name='post__id')
    post_slug = django_filters.CharFilter(field_name='post__slug')
    author = django_filters.NumberFilter(field_name='author__id')
    status = django_filters.ChoiceFilter(choices=Comment.Status.choices)
    
    class Meta:
        model = Comment
        fields = ['post', 'author', 'status']
