"""
PostgreSQL full-text search for blog posts.
"""

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db.models import Q
from .models import Post


def search_posts(query_string, queryset=None):
    """
    Perform full-text search on posts.
    
    Args:
        query_string: Search query
        queryset: Optional base queryset (defaults to published posts)
    
    Returns:
        Queryset of matching posts ordered by relevance
    """
    if queryset is None:
        queryset = Post.objects.filter(status='PUBLISHED')
    
    if not query_string:
        return queryset
    
    # Create search query
    search_query = SearchQuery(query_string)
    
    # Create search vector if not exists
    search_vector = SearchVector('title', weight='A') + \
                    SearchVector('content', weight='B') + \
                    SearchVector('excerpt', weight='C')
    
    # Calculate search rank
    search_rank = SearchRank(search_vector, search_query)
    
    # Filter and order by rank
    results = queryset.annotate(
        rank=search_rank
    ).filter(
        Q(search_vector=search_query) |
        Q(title__icontains=query_string) |
        Q(content__icontains=query_string)
    ).order_by('-rank', '-published_at')
    
    return results


def search_posts_simple(query_string, queryset=None):
    """
    Simple search using icontains (fallback if PostgreSQL search unavailable).
    
    Args:
        query_string: Search query
        queryset: Optional base queryset
    
    Returns:
        Queryset of matching posts
    """
    if queryset is None:
        queryset = Post.objects.filter(status='PUBLISHED')
    
    if not query_string:
        return queryset
    
    return queryset.filter(
        Q(title__icontains=query_string) |
        Q(content__icontains=query_string) |
        Q(excerpt__icontains=query_string)
    ).distinct()
