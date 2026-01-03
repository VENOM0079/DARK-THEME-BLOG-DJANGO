// Dashboard JavaScript

// Check authentication
function checkAuth() {
    if (!api.isAuthenticated()) {
        window.location.href = 'index.html';
        return false;
    }
    return true;
}

// Load user info
function loadUserInfo() {
    const user = api.getCurrentUser();
    if (user) {
        document.getElementById('userName').textContent = user.full_name || user.email;
    }
}

// Show section
function showSection(sectionName) {
    // Update nav
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    event.target.closest('.nav-item')?.classList.add('active');

    // Update content
    document.querySelectorAll('.content-section').forEach(section => section.classList.remove('active'));
    document.getElementById(`${sectionName}-section`)?.classList.add('active');

    // Update title
    const titles = {
        overview: 'Dashboard Overview',
        posts: 'My Posts',
        create: 'Create New Post',
        analytics: 'Analytics',
        settings: 'Settings'
    };
    document.getElementById('pageTitle').textContent = titles[sectionName] || 'Dashboard';
}

// Load dashboard stats
async function loadDashboardStats() {
    try {
        const posts = await api.getPosts({ author: api.getCurrentUser().id });

        const totalPosts = posts.count || 0;
        const totalViews = posts.results?.reduce((sum, post) => sum + (post.view_count || 0), 0) || 0;
        const totalComments = posts.results?.reduce((sum, post) => sum + (post.comment_count || 0), 0) || 0;
        const engagement = totalPosts > 0 ? ((totalComments / totalPosts) * 100).toFixed(1) : 0;

        document.getElementById('totalPosts').textContent = totalPosts;
        document.getElementById('totalViews').textContent = totalViews.toLocaleString();
        document.getElementById('totalComments').textContent = totalComments;
        document.getElementById('engagementRate').textContent = engagement + '%';

        loadRecentPosts(posts.results?.slice(0, 5) || []);
    } catch (error) {
        console.error('Error loading dashboard stats:', error);
    }
}

// Load recent posts in table
function loadRecentPosts(posts) {
    const tbody = document.getElementById('recentPostsBody');

    if (posts.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" style="text-align: center; padding: 3rem;">
                    <p>No posts yet. <a href="#" onclick="show Section('create'); return false;">Create your first post!</a></p>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = posts.map(post => `
        <tr>
            <td>
                <strong>${post.title}</strong>
                <br>
                <small style="color: var(--text-tertiary);">${post.slug}</small>
            </td>
            <td>
                <span class="status-badge status-${post.status.toLowerCase()}">
                    ${post.status}
                </span>
            </td>
            <td>${post.view_count || 0}</td>
            <td>${post.comment_count || 0}</td>
            <td>${formatDate(post.published_at || post.created_at)}</td>
            <td class="table-actions">
                <button class="action-icon-btn" onclick="viewPost('${post.slug}')" title="View">👁️</button>
                <button class="action-icon-btn" onclick="editPost('${post.slug}')" title="Edit">✏️</button>
                <button class="action-icon-btn" onclick="deletePost('${post.slug}')" title="Delete">🗑️</button>
            </td>
        </tr>
    `).join('');
}

// Load my posts
async function loadMyPosts() {
    try {
        const data = await api.getPosts({ author: api.getCurrentUser().id });
        const container = document.getElementById('myPostsList');

        if (data.results && data.results.length > 0) {
            container.innerHTML = data.results.map(post => `
                <div class="post-item">
                    <div>
                        <h3>${post.title}</h3>
                        <p style="color: var(--text-secondary); font-size: 0.875rem;">
                            ${post.excerpt || 'No excerpt'}
                        </p>
                        <div style="margin-top: 0.5rem;">
                            <span class="status-badge status-${post.status.toLowerCase()}">
                                ${post.status}
                            </span>
                            <span style="color: var(--text-tertiary); margin-left: 1rem; font-size: 0.875rem;">
                                ${formatDate(post.created_at)}
                            </span>
                        </div>
                    </div>
                    <div class="table-actions">
                        <button class="action-icon-btn" onclick="viewPost('${post.slug}')">👁️</button>
                        <button class="action-icon-btn" onclick="editPost('${post.slug}')">✏️</button>
                        <button class="action-icon-btn" onclick="deletePost('${post.slug}')">🗑️</button>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p style="text-align: center; padding: 3rem;">No posts yet.</p>';
        }
    } catch (error) {
        console.error('Error loading posts:', error);
    }
}

// Load categories for create form
async function loadCategoriesForForm() {
    try {
        const data = await api.getCategories();
        const select = document.getElementById('postCategories');

        if (data.results) {
            select.innerHTML = data.results.map(cat =>
                `<option value="${cat.id}">${cat.name}</option>`
            ).join('');
        }
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

// Create post form submission
document.getElementById('createPostForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const title = document.getElementById('postTitle').value;
    const content = document.getElementById('postContent').value;
    const excerpt = document.getElementById('postExcerpt').value;
    const status = document.getElementById('postStatus').value;
    const featuredImage = document.getElementById('featuredImage').value;

    const selectedCategories = Array.from(document.getElementById('postCategories').selectedOptions)
        .map(option => parseInt(option.value));

    const tags = document.getElementById('postTags').value
        .split(',')
        .map(tag => tag.trim())
        .filter(tag => tag);

    try {
        const postData = {
            title,
            content,
            excerpt,
            status,
            category_ids: selectedCategories,
            tag_names: tags
        };

        if (featuredImage) {
            postData.featured_image = featuredImage;
        }

        await api.createPost(postData);

        showNotification('Post created successfully!', 'success');
        resetForm();
        showSection('posts');
        loadDashboardStats();
    } catch (error) {
        console.error('Error creating post:', error);
        showNotification(error.message || 'Failed to create post', 'error');
    }
});

// Reset form
function resetForm() {
    document.getElementById('createPostForm')?.reset();
}

// View post
function viewPost(slug) {
    window.open(`post.html?slug=${slug}`, '_blank');
}

// Edit post (placeholder)
function editPost(slug) {
    showNotification('Edit functionality coming soon!', 'info');
}

// Delete post
async function deletePost(slug) {
    if (!confirm('Are you sure you want to delete this post?')) return;

    try {
        // API doesn't have delete endpoint in this implementation
        showNotification('Delete functionality coming soon!', 'info');
    } catch (error) {
        showNotification('Failed to delete post', 'error');
    }
}

// Theme toggle
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
}

// Load theme
function loadTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
}

// Format date
function formatDate(dateString) {
    if (!dateString) return 'Recently';

    const date = new Date(dateString);
    return date.toLocaleDateString();
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6'};
        color: white;
        border-radius: 0.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    if (!checkAuth()) return;

    loadTheme();
    loadUserInfo();
    loadDashboardStats();
    loadCategoriesForForm();

    // Load section based on hash
    const hash = window.location.hash.slice(1);
    if (hash && document.getElementById(`${hash}-section`)) {
        showSection(hash);
    }
});
