"""
Admin configuration for notifications.
"""

from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin for Notification model."""
    
    list_display = ['recipient', 'type', 'message_preview', 'is_read', 'created_at']
    list_filter = ['type', 'is_read', 'created_at']
    search_fields = ['recipient__email', 'message']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
    
    def message_preview(self, obj):
        """Show preview of message."""
        max_length = 50
        if len(obj.message) > max_length:
            return f'{obj.message[:max_length]}...'
        return obj.message
    message_preview.short_description = 'Message'
