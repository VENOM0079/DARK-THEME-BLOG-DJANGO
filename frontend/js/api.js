// API Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// API Helper Functions
class BlogAPI {
    constructor() {
        this.token = localStorage.getItem('token');
    }

    // Get headers with auth token
    getHeaders(includeAuth = false) {
        const headers = {
            'Content-Type': 'application/json',
        };

        if (includeAuth && this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        return headers;
    }

    // Generic API call
    async call(endpoint, options = {}) {
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, {
                ...options,
                headers: this.getHeaders(options.auth),
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'API request failed');
            }

            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Authentication
    async login(email, password) {
        const data = await this.call('/auth/login/', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });

        this.token = data.access;
        localStorage.setItem('token', data.access);
        localStorage.setItem('refreshToken', data.refresh);
        localStorage.setItem('user', JSON.stringify(data.user));

        return data;
    }

    async register(userData) {
        const data = await this.call('/auth/register/', {
            method: 'POST',
            body: JSON.stringify(userData),
        });

        return data;
    }

    logout() {
        this.token = null;
        localStorage.removeItem('token');
        localStorage.removeItem('refreshToken');
        localStorage.removeItem('user');
        window.location.reload();
    }

    getCurrentUser() {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    }

    isAuthenticated() {
        return !!this.token;
    }

    // Posts
    async getPosts(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const endpoint = `/posts/${queryString ? '?' + queryString : ''}`;
        return await this.call(endpoint);
    }

    async getPost(slug) {
        return await this.call(`/posts/${slug}/`);
    }

    async getFeaturedPosts() {
        return await this.call('/posts/featured/');
    }

    async searchPosts(query) {
        return await this.call(`/posts/search/?q=${encodeURIComponent(query)}`);
    }

    async createPost(postData) {
        return await this.call('/posts/', {
            method: 'POST',
            body: JSON.stringify(postData),
            auth: true,
        });
    }

    // Categories
    async getCategories() {
        return await this.call('/categories/');
    }

    async getCategoryPosts(slug) {
        return await this.call(`/categories/${slug}/posts/`);
    }

    // Tags
    async getTags() {
        return await this.call('/tags/');
    }

    async getTrendingTags() {
        return await this.call('/tags/trending/');
    }

    // Comments
    async getComments(postId) {
        return await this.call(`/comments/?post=${postId}`);
    }

    async createComment(commentData) {
        return await this.call('/comments/', {
            method: 'POST',
            body: JSON.stringify(commentData),
            auth: true,
        });
    }

    // Notifications
    async getNotifications() {
        return await this.call('/notifications/', { auth: true });
    }

    async markNotificationRead(id) {
        return await this.call(`/notifications/${id}/mark_read/`, {
            method: 'POST',
            auth: true,
        });
    }
}

// Create global API instance
const api = new BlogAPI();
