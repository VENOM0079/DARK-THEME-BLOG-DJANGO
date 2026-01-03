"""
Custom permissions for role-based access control.
"""

from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Permission class for admin users only."""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_admin


class IsAuthor(permissions.BasePermission):
    """Permission class for authors (can create content)."""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_author


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permission class to allow owners to edit their own objects.
    Read permissions are allowed to any request.
    Write permissions are only allowed to the owner.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions for everyone
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions only for owners or admins
        if hasattr(obj, 'author'):
            return obj.author == request.user or request.user.is_admin
        elif hasattr(obj, 'user'):
            return obj.user == request.user or request.user.is_admin
        else:
            return obj == request.user or request.user.is_admin


class IsOwner(permissions.BasePermission):
    """Permission class to allow only owners to access their objects."""
    
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'author'):
            return obj.author == request.user or request.user.is_admin
        elif hasattr(obj, 'user'):
            return obj.user == request.user or request.user.is_admin
        else:
            return obj == request.user or request.user.is_admin


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Permission class to allow read-only access to everyone,
    but write access only to admins.
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.is_admin
