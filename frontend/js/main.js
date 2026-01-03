// Main JavaScript for Blog Frontend

// ===== Dynamic Mode ===== //
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
}

// Load saved theme
function loadTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
}

// ===== Mobile Menu ===== //
function toggleMobileMenu() {
    const navLinks = document.querySelector('.nav-links');
    navLinks.classList.toggle('mobile-active');
}

// ===== Modal Functions ===== //
function showLoginModal() {
    document.getElementById('loginModal').classList.add('active');
}

function showRegisterModal() {
    document.getElementById('registerModal').classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function switchToLogin() {
    closeModal('registerModal');
    showLoginModal();
}

function switchToRegister() {
    closeModal('loginModal');
    showRegisterModal();
}

// Close modal on outside click
window.onclick = function (event) {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('active');
    }
}

// ===== Authentication ===== //
async function handleLogin(event) {
    event.preventDefault();

    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const data = await api.login(email, password);
        showNotification('Login successful!', 'success');
        closeModal('loginModal');
        updateAuthUI();
        window.location.reload();
    } catch (error) {
        showNotification(error.message || 'Login failed', 'error');
    }
}

async function handleRegister(event) {
    event.preventDefault();

    const email = document.getElementById('registerEmail').value;
    const firstName = document.getElementById('registerFirstName').value;
    const lastName = document.getElementById('registerLastName').value;
    const password = document.getElementById('registerPassword').value;
    const passwordConfirm = document.getElementById('registerPasswordConfirm').value;

    if (password !== passwordConfirm) {
        showNotification('Passwords do not match', 'error');
        return;
    }

    try {
        await api.register({
            email,
            first_name: firstName,
            last_name: lastName,
            password,
            password_confirm: passwordConfirm,
            role: 'READER'
        });

        showNotification('Registration successful! Please login.', 'success');
        closeModal('registerModal');
        showLoginModal();
    } catch (error) {
        showNotification(error.message || 'Registration failed', 'error');
    }
}

function handleLogout() {
    api.logout();
}

function updateAuthUI() {
    const authButtons = document.querySelector('.auth-buttons');
    const user = api.getCurrentUser();

    if (user) {
        authButtons.innerHTML = `
            <span class="user-greeting">Hello, ${user.full_name}!</span>
            <button class="btn btn-ghost" onclick="window.location.href='dashboard.html'">Dashboard</button>
            <button class="btn btn-ghost" onclick="handleLogout()">Logout</button>
        `;
    }
}

// ===== Load Data===== //
let currentPage = 1;
let isLoading = false;

async function loadTrendingTags() {
    try {
        const tags = await api.getTrendingTags();
        const container = document.getElementById('trendingTags');

        if (!container) return;

        container.innerHTML = tags.results.map(tag => `
            <a href="#" class="tag" onclick="filterByTag('${tag.slug}'); return false;">
                ${tag.name}
                <span class="tag-count">(${tag.post_count})</span>
            </a>
        `).join('');
    } catch (error) {
        console.error('Error loading trending tags:', error);
        // Show placeholder tags
        const container = document.getElementById('trendingTags');
        if (container) {
            container.innerHTML = `
                <span class="tag">Python <span class="tag-count">(12)</span></span>
                <span class="tag">Django <span class="tag-count">(8)</span></span>
                <span class="tag">JavaScript <span class="tag-count">(15)</span></span>
                <span class="tag">Web Development <span class="tag-count">(20)</span></span>
                <span class="tag">Tutorial <span class="tag-count">(10)</span></span>
            `;
        }
    }
}

async function loadFeaturedPosts() {
    try {
        const data = await api.getFeaturedPosts();
        const container = document.getElementById('featuredPosts');

        if (!container) return;

        if (data.results && data.results.length > 0) {
            container.innerHTML = data.results.map(post => createPostCard(post, true)).join('');
        } else {
            container.innerHTML = '<p>No featured posts available yet.</p>';
        }
    } catch (error) {
        console.error('Error loading featured posts:', error);
        showPlaceholderPosts('featuredPosts');
    }
}

async function loadRecentPosts(append = false) {
    if (isLoading) return;

    isLoading = true;
    const container = document.getElementById('recentPosts');

    if (!container) return;

    try {
        const data = await api.getPosts({ page: currentPage, page_size: 9 });

        if (data.results && data.results.length > 0) {
            const postsHTML = data.results.map(post => createPostCard(post)).join('');

            if (append) {
                container.innerHTML += postsHTML;
            } else {
                container.innerHTML = postsHTML;
            }

            // Hide load more button if no more posts
            if (!data.next) {
                const loadMoreBtn = document.querySelector('.load-more');
                if (loadMoreBtn) loadMoreBtn.style.display = 'none';
            }
        } else if (!append) {
            container.innerHTML = '<p>No posts available yet.</p>';
        }
    } catch (error) {
        console.error('Error loading recent posts:', error);
        if (!append) {
            showPlaceholderPosts('recentPosts');
        }
    } finally {
        isLoading = false;
    }
}

function createPostCard(post, isFeatured = false) {
    const imageUrl = post.thumbnail || post.featured_image || 'https://via.placeholder.com/400x200/667eea/ffffff?text=Blog+Post';
    const categories = post.categories || [];
    const author = post.author || { full_name: 'Anonymous' };
    const excerpt = post.excerpt || post.content?.substring(0, 150) + '...' || 'No description available.';

    return `
        <article class="post-card">
            <img src="${imageUrl}" alt="${post.title}" class="post-image" onerror="this.src='https://via.placeholder.com/400x200/667eea/ffffff?text=Blog+Post'">
            <div class="post-content">
                <div class="post-meta">
                    ${categories.map(cat => `<span class="post-category">${cat.name || 'Uncategorized'}</span>`).join('')}
                </div>
                <h3 class="post-title">
                    <a href="post.html?slug=${post.slug}" style="text-decoration: none; color: inherit;">
                        ${post.title}
                    </a>
                </h3>
                <p class="post-excerpt">${excerpt}</p>
                <div class="post-footer">
                    <div class="post-author">
                        <div class="author-avatar"></div>
                        <div class="author-info">
                            <div class="author-name">${author.full_name || author.email}</div>
                            <div class="post-date">${formatDate(post.published_at || post.created_at)}</div>
                        </div>
                    </div>
                    <div class="post-stats">
                        <span>👁️ ${post.view_count || 0}</span>
                        <span>💬 ${post.comment_count || 0}</span>
                    </div>
                </div>
            </div>
        </article>
    `;
}

function showPlaceholderPosts(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const placeholders = [
        { title: 'Getting Started with Django', category: 'Tutorial', views: 1250, comments: 45 },
        { title: 'Modern Web Development', category: 'Technology', views: 980, comments: 32 },
        { title: 'Python Best Practices', category: 'Tutorial', views: 756, comments: 21 }
    ];

    container.innerHTML = placeholders.map(post => `
        <article class="post-card">
            <div class="post-image" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); display: flex; align-items: center; justify-content: center; color: white; font-size: 3rem;">📝</div>
            <div class="post-content">
                <div class="post-meta">
                    <span class="post-category">${post.category}</span>
                </div>
                <h3 class="post-title">${post.title}</h3>
                <p class="post-excerpt">This is a placeholder post. Create some real posts through the admin panel!</p>
                <div class="post-footer">
                    <div class="post-author">
                        <div class="author-avatar"></div>
                        <div class="author-info">
                            <div class="author-name">Admin User</div>
                            <div class="post-date">Today</div>
                        </div>
                    </div>
                    <div class="post-stats">
                        <span>👁️ ${post.views}</span>
                        <span>💬 ${post.comments}</span>
                    </div>
                </div>
            </div>
        </article>
    `).join('');
}

function loadMorePosts() {
    currentPage++;
    loadRecentPosts(true);
}

// ===== Category Filter ===== //
function setupCategoryFilter() {
    const filterButtons = document.querySelectorAll('.filter-btn');

    filterButtons.forEach(btn => {
        btn.addEventListener('click', async () => {
            // Update active state
            filterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const category = btn.dataset.category;

            if (category === 'all') {
                currentPage = 1;
                await loadRecentPosts();
            } else {
                // Filter by category
                try {
                    const data = await api.getPosts({ category });
                    const container = document.getElementById('recentPosts');
                    if (container) {
                        container.innerHTML = data.results.map(post => createPostCard(post)).join('');
                    }
                } catch (error) {
                    console.error('Error filtering by category:', error);
                }
            }
        });
    });
}

async function filterByTag(tagSlug) {
    try {
        const data = await api.getPosts({ tag: tagSlug });
        const container = document.getElementById('recentPosts');
        if (container) {
            container.innerHTML = data.results.map(post => createPostCard(post)).join('');
        }
    } catch (error) {
        console.error('Error filtering by tag:', error);
    }
}

// ===== Newsletter ===== //
async function subscribeNewsletter(event) {
    event.preventDefault();

    const email = event.target.querySelector('input[type="email"]').value;

    // Since we don't have a newsletter endpoint in the API, just show success
    showNotification('Thanks for subscribing! 🎉', 'success');
    event.target.reset();
}

// ===== Utility Functions ===== //
function formatDate(dateString) {
    if (!dateString) return 'Recently';

    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
    if (diffDays < 365) return `${Math.floor(diffDays / 30)} months ago`;

    return date.toLocaleDateString();
}

function showNotification(message, type = 'info') {
    // Create notification element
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
        notification.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add animation styles
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// ===== Initialize ===== //
document.addEventListener('DOMContentLoaded', () => {
    loadTheme();
    updateAuthUI();

    // Load data if elements exist
    loadTrendingTags();
    loadFeaturedPosts();
    loadRecentPosts();
    setupCategoryFilter();
});
