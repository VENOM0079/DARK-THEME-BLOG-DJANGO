// Categories Page JavaScript

async function loadCategories() {
    try {
        const data = await api.getCategories();
        const container = document.getElementById('categoriesGrid');

        if (!container) return;

        if (data.results && data.results.length > 0) {
            container.innerHTML = data.results.map(category => createCategoryCard(category)).join('');
        } else {
            container.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; padding: 3rem;">
                    <h3>No categories available yet</h3>
                    <p style="color: var(--text-secondary); margin-top: 1rem;">Categories will appear here once they are created.</p>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading categories:', error);
        showPlaceholderCategories();
    }
}

function createCategoryCard(category) {
    const colors = ['#667eea', '#f093fb', '#4facfe', '#43e97b', '#fa709a'];
    const randomColor = colors[Math.floor(Math.random() * colors.length)];
    const postCount = category.post_count || 0;

    return `
        <div class="category-card" onclick="loadCategoryPosts('${category.slug}', '${category.name}', '${category.description || ''}')">
            <div class="category-icon" style="background: linear-gradient(135deg, ${randomColor}, ${randomColor}cc);">
                ${getCategoryIcon(category.name)}
            </div>
            <h3>${category.name}</h3>
            <p>${category.description || 'Explore articles in this category'}</p>
            <div class="category-stats">
                <span>📝 ${postCount} post${postCount !== 1 ? 's' : ''}</span>
            </div>
        </div>
    `;
}

function getCategoryIcon(name) {
    const iconMap = {
        'technology': '💻',
        'lifestyle': '🌟',
        'tutorial': '📚',
        'tutorials': '📚',
        'review': '⭐',
        'reviews': '⭐',
        'news': '📰',
        'business': '💼',
        'health': '🏥',
        'travel': '✈️',
        'food': '🍔',
        'sports': '⚽',
        'entertainment': '🎬',
        'science': '🔬',
    };

    const key = name.toLowerCase();
    return iconMap[key] || '📌';
}

function showPlaceholderCategories() {
    const container = document.getElementById('categoriesGrid');
    if (!container) return;

    const placeholders = [
        { name: 'Technology', description: 'Latest in tech and innovation', count: 24 },
        { name: 'Lifestyle', description: 'Life, culture, and inspiration', count: 18 },
        { name: 'Tutorials', description: 'Step-by-step guides and how-tos', count: 32 },
        { name: 'Reviews', description: 'Product and service reviews', count: 15 },
        { name: 'Business', description: 'Entrepreneurship and business tips', count: 12 },
        { name: 'Travel', description: 'Destinations and travel guides', count: 20 }
    ];

    container.innerHTML = placeholders.map(cat => `
        <div class="category-card">
            <div class="category-icon" style="background: linear-gradient(135deg, #667eea, #764ba2);">
                ${getCategoryIcon(cat.name)}
            </div>
            <h3>${cat.name}</h3>
            <p>${cat.description}</p>
            <div class="category-stats">
                <span>📝 ${cat.count} posts</span>
            </div>
        </div>
    `).join('');
}

async function loadCategoryPosts(slug, name, description) {
    try {
        const data = await api.getCategoryPosts(slug);
        const section = document.getElementById('categoryPostsSection');
        const titleEl = document.getElementById('categoryTitle');
        const descEl = document.getElementById('categoryDescription');
        const postsEl = document.getElementById('categoryPosts');

        if (!section || !titleEl || !descEl || !postsEl) return;

        titleEl.textContent = `${name} Posts`;
        descEl.textContent = description || `All posts in ${name}`;

        if (data.results && data.results.length > 0) {
            postsEl.innerHTML = data.results.map(post => createPostCard(post)).join('');
            section.style.display = 'block';
            section.scrollIntoView({ behavior: 'smooth' });
        } else {
            postsEl.innerHTML = '<p>No posts in this category yet.</p>';
            section.style.display = 'block';
        }
    } catch (error) {
        console.error('Error loading category posts:', error);
        showNotification('Failed to load posts', 'error');
    }
}

// Add styles for categories
const style = document.createElement('style');
style.textContent = `
    .page-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 4rem 0;
        text-align: center;
        color: white;
        margin-bottom: 3rem;
    }
    
    .page-header h1 {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    .page-header p {
        font-size: 1.25rem;
        opacity: 0.9;
    }
    
    .categories-section {
        padding: 2rem 0 4rem;
    }
    
    .categories-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 2rem;
    }
    
    .category-card {
        background: var(--bg-primary);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 2rem;
        text-align: center;
        transition: var(--transition);
        cursor: pointer;
    }
    
    .category-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 12px 32px var(--shadow-lg);
    }
    
    .category-icon {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2.5rem;
        margin: 0 auto 1.5rem;
    }
    
    .category-card h3 {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
        color: var(--text-primary);
    }
    
    .category-card p {
        color: var(--text-secondary);
        margin-bottom: 1rem;
    }
    
    .category-stats {
        padding-top: 1rem;
        border-top: 1px solid var(--border);
        color: var(--text-tertiary);
        font-size: 0.875rem;
    }
    
    .category-posts {
        padding: 3rem 0;
        background: var(--bg-secondary);
    }
    
    .category-header {
        text-align: center;
        margin-bottom: 3rem;
    }
    
    .category-header h2 {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
    
    .category-header p {
        color: var(--text-secondary);
        font-size: 1.125rem;
    }
    
    @media (max-width: 768px) {
        .categories-grid {
            grid-template-columns: 1fr;
        }
        
        .page-header h1 {
            font-size: 2rem;
        }
    }
`;
document.head.appendChild(style);

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadTheme();
    updateAuthUI();
    loadCategories();
});
