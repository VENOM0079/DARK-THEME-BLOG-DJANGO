"""
Celery tasks for notifications.
"""

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Notification


@shared_task
def send_notification_email(notification_id):
    """
    Send email notification asynchronously.
    
    Args:
        notification_id: ID of notification to send
    """
    try:
        notification = Notification.objects.get(id=notification_id)
        
        send_mail(
            subject=f'New {notification.type} Notification',
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.recipient.email],
            fail_silently=False,
        )
        
        return f'Email sent to {notification.recipient.email}'
    
    except Notification.DoesNotExist:
        return f'Notification {notification_id} not found'


@shared_task
def cleanup_old_notifications():
    """
    Clean up old read notifications (older than 30 days).
    """
    from django.utils import timezone
    from datetime import timedelta
    
    threshold_date = timezone.now() - timedelta(days=30)
    deleted_count = Notification.objects.filter(
        is_read=True,
        created_at__lt=threshold_date
    ).delete()[0]
    
    return f'Deleted {deleted_count} old notifications'


@shared_task
def send_batch_notifications(user_id, notification_data_list):
    """
    Create and send multiple notifications in batch.
    
    Args:
        user_id: Recipient user ID
        notification_data_list: List of notification data dicts
    """
    from django.contrib.auth import get_user_model
    
    User = get_user_model()
    
    try:
        user = User.objects.get(id=user_id)
        created_count = 0
        
        for data in notification_data_list:
            notification = Notification.objects.create(
                recipient=user,
                type=data.get('type'),
                message=data.get('message')
            )
            created_count += 1
            
            # Optionally send email
            if data.get('send_email', False):
                send_notification_email.delay(notification.id)
        
        return f'Created {created_count} notifications for user {user_id}'
    
    except User.DoesNotExist:
        return f'User {user_id} not found'
