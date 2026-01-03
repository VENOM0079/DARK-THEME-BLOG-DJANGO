// Post Detail Page JavaScript

let currentPost = null;

// Get post slug from URL
function getPostSlug() {
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get('slug');
}

// Load post data
async function loadPost() {
    const slug = getPostSlug();

    if (!slug) {
        showNotification('No post specified', 'error');
        window.location.href = 'index.html';
        return;
    }

    try {
        currentPost = await api.getPost(slug);
        renderPost(currentPost);
        loadComments(currentPost.id);
        loadRelatedPosts(currentPost.categories);
    } catch (error) {
        console.error('Error loading post:', error);
        showNotification('Post not found', 'error');
        setTimeout(() => window.location.href = 'index.html', 2000);
    }
}

// Render post content
function renderPost(post) {
    // Update page title
    document.getElementById('pageTitle').textContent = `${post.title} - ModernBlog`;

    // Render header
    const headerEl = document.getElementById('postHeader');
    const categories = post.categories || [];
    const author = post.author || { full_name: 'Anonymous', email: '' };

    headerEl.innerHTML = `
        <div class="post-header-content">
            ${categories.length > 0 ? `<div class="post-header-category">${categories[0].name}</div>` : ''}
            <h1>${post.title}</h1>
            <div class="post-header-meta">
                <div class="post-header-author">
                    <div class="author-avatar"></div>
                    <span>${author.full_name || author.email}</span>
                </div>
                <span>📅 ${formatDate(post.published_at || post.created_at)}</span>
                <span>⏱️ ${post.reading_time || 5} min read</span>
                <span>👁️ ${post.view_count || 0} views</span>
            </div>
        </div>
    `;

    // Add feature image if available
    if (post.featured_image) {
        headerEl.style.backgroundImage = `url(${post.featured_image})`;
        headerEl.style.backgroundSize = 'cover';
        headerEl.style.backgroundPosition = 'center';
    }

    // Render body
    const bodyEl = document.getElementById('postBody');
    bodyEl.innerHTML = formatContent(post.content);

    // Render tags
    const tagsEl = document.getElementById('postTags');
    const tags = post.tags || [];
    if (tags.length > 0) {
        tagsEl.innerHTML = tags.map(tag =>
            `<a href="index.html#tag-${tag.slug}" class="post-tag">#${tag.name}</a>`
        ).join('');
    }

    // Render share buttons
    renderShareButtons(post);

    // Render author card
    renderAuthorCard(author);
}

// Format post content
function formatContent(content) {
    if (!content) return '<p>No content available.</p>';

    // Convert markdown-like syntax to HTML
    let formatted = content
        .replace(/\n\n/g, '</p><p>')
        .replace(/\n/g, '<br>');

    return `<p>${formatted}</p>`;
}

// Render share buttons
function renderShareButtons(post) {
    const shareEl = document.getElementById('shareButtons');
    const url = window.location.href;
    const title = encodeURIComponent(post.title);

    shareEl.innerHTML = `
        <a href="https://twitter.com/intent/tweet?url=${url}&text=${title}" 
           target="_blank" class="share-btn share-btn-twitter">
            🐦 Twitter
        </a>
        <a href="https://www.facebook.com/sharer/sharer.php?u=${url}" 
           target="_blank" class="share-btn share-btn-facebook">
            📘 Facebook
        </a>
        <a href="https://www.linkedin.com/sharing/share-offsite/?url=${url}" 
           target="_blank" class="share-btn share-btn-linkedin">
            💼 LinkedIn
        </a>
        <button onclick="copyToClipboard('${url}')" class="share-btn share-btn-copy">
            📋 Copy Link
        </button>
    `;
}

// Copy to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('Link copied to clipboard!', 'success');
    }).catch(() => {
        showNotification('Failed to copy link', 'error');
    });
}

// Render author card
function renderAuthorCard(author) {
    const authorEl = document.getElementById('authorCard');

    authorEl.innerHTML = `
        <div class="author-avatar-large"></div>
        <h3 class="author-name-large">${author.full_name || author.email}</h3>
        <p class="author-bio">${author.bio || 'Content creator and blogger sharing insights on various topics.'}</p>
        <div class="author-stats">
            <div class="stat">
                <div class="stat-value">${author.post_count || 12}</div>
                <div class="stat-label">Posts</div>
            </div>
            <div class="stat">
                <div class="stat-value">1.2K</div>
                <div class="stat-label">Followers</div>
            </div>
        </div>
    `;
}

// Load comments
async function loadComments(postId) {
    try {
        const data = await api.getComments(postId);
        const commentsEl = document.getElementById('commentsContainer');

        if (data.results && data.results.length > 0) {
            commentsEl.innerHTML = data.results
                .filter(comment => comment.status === 'APPROVED')
                .map(comment => renderComment(comment))
                .join('');
        } else {
            commentsEl.innerHTML = '<p>No comments yet. Be the first to comment!</p>';
        }
    } catch (error) {
        console.error('Error loading comments:', error);
        document.getElementById('commentsContainer').innerHTML =
            '<p>Be the first to leave a comment!</p>';
    }
}

// Render single comment
function renderComment(comment) {
    const author = comment.author || { full_name: 'Anonymous' };

    return `
        <div class="comment">
            <div class="comment-header">
                <span class="comment-author">${author.full_name || author.email}</span>
                <span class="comment-date">${formatDate(comment.created_at)}</span>
            </div>
            <div class="comment-body">${comment.content}</div>
        </div>
    `;
}

// Submit comment
async function submitComment(event) {
    event.preventDefault();

    if (!api.isAuthenticated()) {
        showNotification('Please login to comment', 'error');
        showLoginModal();
        return;
    }

    if (!currentPost) {
        showNotification('Post not loaded', 'error');
        return;
    }

    const form = event.target;
    const content = form.querySelector('textarea').value;

    try {
        await api.createComment({
            post: currentPost.id,
            content: content,
            parent: null
        });

        showNotification('Comment submitted! It will appear after moderation.', 'success');
        form.reset();

        // Reload comments
        setTimeout(() => loadComments(currentPost.id), 1000);
    } catch (error) {
        console.error('Error submitting comment:', error);
        showNotification(error.message || 'Failed to submit comment', 'error');
    }
}

// Load related posts
async function loadRelatedPosts(categories) {
    const relatedEl = document.getElementById('relatedPosts');

    if (!categories || categories.length === 0) {
        relatedEl.innerHTML = '<p>No related posts found.</p>';
        return;
    }

    try {
        const data = await api.getPosts({
            category: categories[0].id,
            page_size: 3
        });

        if (data.results && data.results.length > 0) {
            // Filter out current post
            const related = data.results.filter(p => p.slug !== currentPost?.slug);

            if (related.length > 0) {
                relatedEl.innerHTML = related.map(post => `
                    <div class="related-post">
                        <img src="${post.thumbnail || 'https://via.placeholder.com/80/667eea/ffffff?text=Post'}" 
                             alt="${post.title}" 
                             class="related-post-image"
                             onerror="this.src='https://via.placeholder.com/80/667eea/ffffff?text=Post'">
                        <div class="related-post-content">
                            <div class="related-post-title">
                                <a href="post.html?slug=${post.slug}">${post.title}</a>
                            </div>
                            <div class="related-post-date">${formatDate(post.published_at || post.created_at)}</div>
                        </div>
                    </div>
                `).join('');
            } else {
                relatedEl.innerHTML = '<p>No related posts found.</p>';
            }
        } else {
            relatedEl.innerHTML = '<p>No related posts found.</p>';
        }
    } catch (error) {
        console.error('Error loading related posts:', error);
        relatedEl.innerHTML = '<p>Unable to load related posts.</p>';
    }
}

// Initialize page
document.addEventListener('DOMContentLoaded', () => {
    loadTheme();
    updateAuthUI();
    loadPost();
});
