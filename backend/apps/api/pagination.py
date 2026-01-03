"""
Custom pagination classes for API.
"""

from rest_framework.pagination import PageNumberPagination, CursorPagination


class StandardPagination(PageNumberPagination):
    """Standard pagination for most endpoints."""
    
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class LargePagination(PageNumberPagination):
    """Pagination for endpoints with large result sets."""
    
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200


class InfiniteScrollPagination(CursorPagination):
    """Cursor-based pagination for infinite scroll."""
    
    page_size = 20
    ordering = '-created_at'
    cursor_query_param = 'cursor'
