"""
Admin configuration for blog app.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Tag, Post, Comment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for Category model."""
    
    list_display = ['name', 'slug', 'parent', 'post_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Admin for Tag model."""
    
    list_display = ['name', 'slug', 'post_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']


class CommentInline(admin.TabularInline):
    """Inline admin for comments."""
    
    model = Comment
    extra = 0
    fields = ['author', 'content', 'status', 'created_at']
    readonly_fields = ['author', 'created_at']
    can_delete = True


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Admin for Post model."""
    
    list_display = [
        'title', 'author', 'status_badge', 'view_count',
        'published_at', 'created_at'
    ]
    list_filter = ['status', 'created_at', 'published_at', 'categories', 'tags']
    search_fields = ['title', 'content', 'author__email']
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ['categories', 'tags']
    date_hierarchy = 'published_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'author', 'excerpt', 'content')
        }),
        ('Media', {
            'fields': ('featured_image', 'thumbnail')
        }),
        ('Classification', {
            'fields': ('status', 'categories', 'tags')
        }),
        ('SEO', {
            'fields': ('meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('Statistics', {
            'fields': ('view_count', 'published_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['view_count', 'created_at', 'updated_at', 'thumbnail']
    inlines = [CommentInline]
    
    actions = ['publish_posts', 'unpublish_posts']
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        if obj.status == 'PUBLISHED':
            color = 'green'
        else:
            color = 'orange'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            color, obj.status
        )
    status_badge.short_description = 'Status'
    
    def publish_posts(self, request, queryset):
        """Bulk action to publish posts."""
        from django.utils import timezone
        updated = queryset.filter(status='DRAFT').update(
            status='PUBLISHED',
            published_at=timezone.now()
        )
        self.message_user(request, f'{updated} post(s) published successfully.')
    publish_posts.short_description = 'Publish selected posts'
    
    def unpublish_posts(self, request, queryset):
        """Bulk action to unpublish posts."""
        updated = queryset.filter(status='PUBLISHED').update(status='DRAFT')
        self.message_user(request, f'{updated} post(s) unpublished successfully.')
    unpublish_posts.short_description = 'Unpublish selected posts'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin for Comment model."""
    
    list_display = [
        'author', 'post', 'content_preview', 'status_badge',
        'created_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['content', 'author__email', 'post__title']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Comment Information', {
            'fields': ('post', 'author', 'parent', 'content')
        }),
        ('Moderation', {
            'fields': ('status', 'ip_address')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'ip_address']
    
    actions = ['approve_comments', 'reject_comments']
    
    def content_preview(self, obj):
        """Show preview of comment content."""
        max_length = 50
        if len(obj.content) > max_length:
            return f'{obj.content[:max_length]}...'
        return obj.content
    content_preview.short_description = 'Content'
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'APPROVED': 'green',
            'PENDING': 'orange',
            'REJECTED': 'red'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            color, obj.status
        )
    status_badge.short_description = 'Status'
    
    def approve_comments(self, request, queryset):
        """Bulk action to approve comments."""
        updated = queryset.update(status='APPROVED')
        self.message_user(request, f'{updated} comment(s) approved successfully.')
    approve_comments.short_description = 'Approve selected comments'
    
    def reject_comments(self, request, queryset):
        """Bulk action to reject comments."""
        updated = queryset.update(status='REJECTED')
        self.message_user(request, f'{updated} comment(s) rejected successfully.')
    reject_comments.short_description = 'Reject selected comments'
