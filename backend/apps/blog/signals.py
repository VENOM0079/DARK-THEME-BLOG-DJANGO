"""
Signal handlers for blog app.
"""

from django.db.models.signals import post_save, m2m_changed, post_delete
from django.dispatch import receiver
from django.contrib.postgres.search import SearchVector
from .models import Post, Category, Tag, Comment
from .utils import generate_thumbnail


@receiver(post_save, sender=Post)
def generate_post_thumbnail(sender, instance, created, **kwargs):
    """Generate thumbnail when post is saved with featured image."""
    if instance.featured_image and not instance.thumbnail:
        thumbnail = generate_thumbnail(instance.featured_image)
        if thumbnail:
            instance.thumbnail.save(thumbnail.name, thumbnail, save=False)
            # Update search vector
            Post.objects.filter(pk=instance.pk).update(
                search_vector=(
                    SearchVector('title', weight='A') +
                    SearchVector('content', weight='B') +
                    SearchVector('excerpt', weight='C')
                )
            )


@receiver(post_save, sender=Post)
def update_search_vector(sender, instance, **kwargs):
    """Update full-text search vector on post save."""
    if not instance.search_vector:
        Post.objects.filter(pk=instance.pk).update(
            search_vector=(
                SearchVector('title', weight='A') +
                SearchVector('content', weight='B') +
                SearchVector('excerpt', weight='C')
            )
        )


@receiver(m2m_changed, sender=Post.categories.through)
def update_category_count(sender, instance, action, **kwargs):
    """Update category post count when posts are added/removed."""
    if action in ['post_add', 'post_remove', 'post_clear']:
        for category in Category.objects.all():
            category.post_count = category.posts.filter(status='PUBLISHED').count()
            category.save(update_fields=['post_count'])


@receiver(m2m_changed, sender=Post.tags.through)
def update_tag_count(sender, instance, action, **kwargs):
    """Update tag post count when posts are added/removed."""
    if action in ['post_add', 'post_remove', 'post_clear']:
        for tag in Tag.objects.all():
            tag.post_count = tag.posts.filter(status='PUBLISHED').count()
            tag.save(update_fields=['post_count'])


@receiver(post_delete, sender=Post)
def update_counts_on_delete(sender, instance, **kwargs):
    """Update category and tag counts when post is deleted."""
    for category in instance.categories.all():
        category.post_count = category.posts.filter(status='PUBLISHED').count()
        category.save(update_fields=['post_count'])
    
    for tag in instance.tags.all():
        tag.post_count = tag.posts.filter(status='PUBLISHED').count()
        tag.save(update_fields=['post_count'])


@receiver(post_save, sender=Comment)
def notify_on_new_comment(sender, instance, created, **kwargs):
    """Send notification when new comment is created."""
    if created and instance.status == 'APPROVED':
        # TODO: Send notification to post author
        # This would typically use Celery task to send email/notification
        pass
