"""
Utility functions for blog app.
"""

import os
from PIL import Image
from django.core.files.base import ContentFile
from django.utils.text import slugify
from io import BytesIO
from django.conf import settings


def generate_thumbnail(image_field, size=(400, 300)):
    """
    Generate thumbnail from image field.
    
    Args:
        image_field: ImageField instance
        size: Tuple of (width, height)
    
    Returns:
        ContentFile with thumbnail image
    """
    if not image_field:
        return None
    
    try:
        img = Image.open(image_field)
        
        # Convert RGBA to RGB if necessary
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        
        # Calculate new size maintaining aspect ratio
        img.thumbnail(size, Image.Resampling.LANCZOS)
        
        # Save to BytesIO
        thumb_io = BytesIO()
        img.save(thumb_io, format='JPEG', quality=85, optimize=True)
        thumb_io.seek(0)
        
        # Get filename
        filename = os.path.basename(image_field.name)
        name, ext = os.path.splitext(filename)
        thumbnail_filename = f'{name}_thumb.jpg'
        
        return ContentFile(thumb_io.read(), name=thumbnail_filename)
    
    except Exception as e:
        print(f'Error generating thumbnail: {e}')
        return None


def optimize_image(image_field, max_size=(1920, 1080)):
    """
    Optimize image for web.
    
    Args:
        image_field: ImageField instance
        max_size: Maximum dimensions (width, height)
    
    Returns:
        ContentFile with optimized image
    """
    if not image_field:
        return None
    
    try:
        img = Image.open(image_field)
        
        # Convert to RGB if necessary
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        
        # Resize if larger than max_size
        if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Save optimized
        output = BytesIO()
        img.save(output, format='JPEG', quality=85, optimize=True)
        output.seek(0)
        
        filename = os.path.basename(image_field.name)
        name, ext = os.path.splitext(filename)
        optimized_filename = f'{name}.jpg'
        
        return ContentFile(output.read(), name=optimized_filename)
    
    except Exception as e:
        print(f'Error optimizing image: {e}')
        return None


def generate_unique_slug(model_class, title, instance_id=None):
    """
    Generate unique slug for a model instance.
    
    Args:
        model_class: Model class
        title: Title to create slug from
        instance_id: ID of current instance (for updates)
    
    Returns:
        Unique slug string
    """
    base_slug = slugify(title)
    slug = base_slug
    counter = 1
    
    queryset = model_class.objects.all()
    if instance_id:
        queryset = queryset.exclude(id=instance_id)
    
    while queryset.filter(slug=slug).exists():
        slug = f'{base_slug}-{counter}'
        counter += 1
    
    return slug


def extract_excerpt(content, max_length=500):
    """
    Extract excerpt from content.
    
    Args:
        content: Full content text
        max_length: Maximum excerpt length
    
    Returns:
        Excerpt string
    """
    if len(content) <= max_length:
        return content
    
    # Try to cut at sentence
    excerpt = content[:max_length]
    last_period = excerpt.rfind('.')
    last_exclamation = excerpt.rfind('!')
    last_question = excerpt.rfind('?')
    
    last_sentence_end = max(last_period, last_exclamation, last_question)
    
    if last_sentence_end > max_length * 0.7:  # At least 70% of max_length
        return excerpt[:last_sentence_end + 1]
    
    # Otherwise cut at word
    last_space = excerpt.rfind(' ')
    if last_space > 0:
        return excerpt[:last_space] + '...'
    
    return excerpt + '...'


def get_reading_time(content):
    """
    Calculate estimated reading time.
    
    Args:
        content: Text content
    
    Returns:
        Reading time in minutes
    """
    words = len(content.split())
    return max(1, words // 200)  # Average reading speed: 200 words/minute


def generate_share_urls(post):
    """
    Generate social media share URLs for a post.
    
    Args:
        post: Post instance
    
    Returns:
        Dictionary of share URLs
    """
    from urllib.parse import quote
    
    post_url = f"https://example.com{post.get_absolute_url()}"  # Update with your domain
    title = quote(post.title)
    
    return {
        'twitter': f'https://twitter.com/intent/tweet?url={post_url}&text={title}',
        'facebook': f'https://www.facebook.com/sharer/sharer.php?u={post_url}',
        'linkedin': f'https://www.linkedin.com/sharing/share-offsite/?url={post_url}',
        'reddit': f'https://reddit.com/submit?url={post_url}&title={title}',
        'email': f'mailto:?subject={title}&body={post_url}'
    }
