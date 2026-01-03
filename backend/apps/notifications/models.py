"""
Models for notification system.
"""

from django.db import models
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class Notification(models.Model):
    """Model for user notifications."""
    
    class Type(models.TextChoices):
        COMMENT = 'COMMENT', 'New Comment'
        REPLY = 'REPLY', 'Comment Reply'
        MENTION = 'MENTION', 'Mention'
        LIKE = 'LIKE', 'Like'
        FOLLOW = 'FOLLOW', 'New Follower'
        POST_PUBLISHED = 'POST_PUBLISHED', 'Post Published'
    
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    type = models.CharField(max_length=20, choices=Type.choices)
    message = models.TextField()
    
    # Generic relation to any model
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f'{self.type} notification for {self.recipient}'
