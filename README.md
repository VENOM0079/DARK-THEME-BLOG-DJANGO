# Django Blog Application

A full-featured blog platform built with Django 5.0, featuring user authentication, role-based access control, RESTful API, comment system, and modern UI designs.

## 📋 Features

### Backend
- **User Authentication**: Complete signup, login, logout, password reset functionality
- **Role-Based Access Control**: Admin, Author, and Reader roles with granular permissions
- **Blog Management**: Full CRUD operations for posts with draft/publish workflow
- **Categories & Tags**: Organize content with hierarchical categories and tags
- **Comment System**: Nested comments with moderation tools (approve/reject)
- **RESTful API**: Comprehensive API endpoints with JWT authentication
- **Search**: PostgreSQL full-text search with ranking
- **Caching**: Redis-bed caching for improved performance
- **Notifications**: In-app and email notifications via Celery
- **SEO Optimization**: Meta descriptions, keywords, and friendly URLs
- **Image Processing**: Automatic thumbnail generation and optimization
- **API Documentation**: Interactive Swagger/OpenAPI documentation

### Frontend Designs
Professional UI/UX mockups included:
- Homepage (light and dark modes)
- Post detail page with comments
- Author dashboard
- Admin dashboard  
- Authentication pages
- Mobile responsive layouts
- Component library

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional but recommended)

### Installation with Docker (Recommended)

1. **Clone and navigate to directory**:
   ```bash
   cd C:jOHN\django-blog-app
   ```

2. **Environment setup**:
   ```bash
   copy .env.example .env
   # Edit .env with your settings
   ```

3. **Start services**:
   ```bash
   docker-compose up --build
   ```

4. **Run migrations**:
   ```bash
   docker-compose exec web python manage.py migrate
   ```

5. **Create superuser**:
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

6. **Access the application**:
   - API: http://localhost:8000/api/
   - Admin: http://localhost:8000/admin/
   - API Docs: http://localhost:8000/api/docs/

### Manual Installation

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure PostgreSQL**:
   - Create database: `blogdb`
   - Update `.env` with credentials

4. **Start Redis**:
   ```bash
   redis-server
   ```

5. **Run migrations**:
   ```bash
   cd backend
   python manage.py migrate
   ```

6. **Create superuser**:
   ```bash
   python manage.py createsuperuser
   ```

7. **Start development server**:
   ```bash
   python manage.py runserver
   ```

8. **Start Celery worker** (in another terminal):
   ```bash
   celery -A config worker --loglevel=info
   ```

## 📁 Project Structure

```
django-blog-app/
├── backend/
│   ├── config/              # Project settings and configuration
│   ├── apps/
│   │   ├── accounts/        # User authentication and profiles
│   │   ├── blog/            # Blog posts, categories, tags, comments
│   │   ├── api/             # API routing and pagination
│   │   └── notifications/   # Notification system
│   ├── media/               # User-uploaded files
│   ├── static/              # Static assets
│   └── manage.py
├── designs/                 # UI/UX mockup images
├── docs/                    # Documentation
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## 🔑 Environment Variables

See `.env.example` for all available configuration options. Key settings:

- `SECRET_KEY`: Django secret key (change in production!)
- `DEBUG`: Set to `False` in production
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`: PostgreSQL credentials
- `REDIS_URL`: Redis connection string
- `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`: Email configuration

## 🧪 Running Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.accounts
python manage.py test apps.blog

# With coverage
coverage run --source='.' manage.py test
coverage report
```

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - Login (returns JWT tokens)
- `POST /api/auth/token/refresh/` - Refresh access token
- `GET /api/auth/profile/` - Get current user profile
- `PUT /api/auth/profile/` - Update profile
- `POST /api/auth/password/change/` - Change password
- `POST /api/auth/password/reset/` - Request password reset

### Blog Posts
- `GET /api/posts/` - List all published posts
- `POST /api/posts/` - Create new post (authors only)
- `GET /api/posts/{slug}/` - Get post detail
- `PUT /api/posts/{slug}/` - Update post (owner/admin)
- `DELETE /api/posts/{slug}/` - Delete post (owner/admin)
- `GET /api/posts/featured/` - Get featured posts
- `GET /api/posts/search/?q={query}` - Search posts
- `POST /api/posts/{slug}/publish/` - Publish draft post
- `GET /api/posts/my_posts/` - Get current user's posts

### Categories & Tags
- `GET /api/categories/` - List categories
- `GET /api/categories/{slug}/posts/` - Get posts in category
- `GET /api/tags/` - List tags
- `GET /api/tags/trending/` - Get trending tags

### Comments
- `GET /api/comments/` - List comments
- `POST /api/comments/` - Create comment
- `POST /api/comments/{id}/approve/` - Approve comment (admin)
- `POST /api/comments/{id}/reject/` - Reject comment (admin)

See `/api/docs/` for complete interactive documentation.

## 🎨 UI Designs

Professional mockup designs are located in the `designs/` folder:

1. **homepage_light_design.png** - Homepage with light theme
2. **homepage_dark_design.png** - Homepage with dark theme
3. **post_detail_design.png** - Blog post detail page
4. **author_dashboard_design.png** - Author dashboard interface
5. **admin_dashboard_design.png** - Admin panel design
6. **auth_pages_design.png** - Login/signup/reset pages

These designs can be handed off to frontend developers for implementation.

## 🔐 User Roles

- **Admin**: Full access to all features including user management
- **Author**: Can create, edit, and publish their own posts
- **Reader**: Can read posts and comment (with moderation)

## 🚢 Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed deployment instructions.

### Quick Deployment Steps

1. Set `DEBUG=False` in production
2. Configure `ALLOWED_HOSTS`
3. Set secure `SECRET_KEY`
4. Enable HTTPS/SSL settings
5. Configure production database
6. Set up static file serving
7. Configure email backend
8. Deploy with Docker or your preferred method

## 📝 License

[Add your license here]

## 🤝 Contributing

[Add contribution guidelines]

## 📧 Support

[Add support contact information]

---

**Built with**: Django 5.0, Django REST Framework, PostgreSQL, Redis, Celery, Docker
