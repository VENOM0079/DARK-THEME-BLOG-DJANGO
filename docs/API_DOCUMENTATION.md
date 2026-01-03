# API Documentation

Complete API reference for the Django Blog Application.

## Base URL

```
http://localhost:8000/api/
```

## Authentication

The API uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-access-token>
```

## Authentication Endpoints

### Register User

**POST** `/api/auth/register/`

Create a new user account.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "securepass123",
  "password_confirm": "securepass123",
  "first_name": "John",
  "last_name": "Doe",
  "role": "READER"
}
```

**Response** (201 Created):
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "READER"
  },
  "message": "User registered successfully."
}
```

### Login

**POST** `/api/auth/login/`

Authenticate and receive JWT tokens.

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "securepass123"
}
```

**Response** (200 OK):
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "role": "READER",
    "full_name": "John Doe"
  }
}
```

### Refresh Token

**POST** `/api/auth/token/refresh/`

Get a new access token using refresh token.

**Request Body**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

## Post Endpoints

### List Posts

**GET** `/api/posts/`

Get paginated list of published posts.

**Query Parameters**:
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 20, max: 100)
- `status`: Filter by status (DRAFT, PUBLISHED)
- `author`: Filter by author ID
- `category`: Filter by category ID
- `tag`: Filter by tag ID
- `search`: Search in title and content

**Response** (200 OK):
```json
{
  "count": 50,
  "next": "http://localhost:8000/api/posts/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "My First Post",
      "slug": "my-first-post",
      "author": {
        "id": 1,
        "email": "author@example.com",
        "full_name": "John Author"
      },
      "excerpt": "This is an excerpt...",
      "thumbnail": "/media/posts/thumbnails/2024/01/01/image_thumb.jpg",
      "status": "PUBLISHED",
      "categories": [...],
      "tags": [...],
      "view_count": 150,
      "reading_time": 5,
      "comment_count": 10,
      "published_at": "2024-01-01T10:00:00Z"
    }
  ]
}
```

### Get Post Detail

**GET** `/api/posts/{slug}/`

Get full post details including comments.

**Response** (200 OK):
```json
{
  "id": 1,
  "title": "My First Post",
  "slug": "my-first-post",
  "author": {...},
  "content": "Full post content in markdown...",
  "featured_image": "/media/posts/2024/01/01/image.jpg",
  "categories": [...],
  "tags": [...],
  "comments": [
    {
      "id": 1,
      "author": {...},
      "content": "Great post!",
      "replies": [...]
    }
  ],
  "share_urls": {
    "twitter": "https://twitter.com/intent/tweet?url=...",
    "facebook": "https://www.facebook.com/sharer/...",
    "linkedin": "https://www.linkedin.com/sharing/..."
  },
  "meta_description": "SEO description",
  "published_at": "2024-01-01T10:00:00Z"
}
```

### Create Post

**POST** `/api/posts/`

Create a new draft post (requires authentication, author role).

**Request Body**:
```json
{
  "title": "New Post Title",
  "content": "Full post content...",
  "excerpt": "Short excerpt",
  "featured_image": <file>,
  "category_ids": [1, 2],
  "tag_ids": [3, 4, 5],
  "status": "DRAFT",
  "meta_description": "SEO description"
}
```

**Response** (201 Created):
```json
{
  "id": 2,
  "title": "New Post Title",
  "slug": "new-post-title",
  "status": "DRAFT",
  ...
}
```

### Update Post

**PUT/PATCH** `/api/posts/{slug}/`

Update post (requires authentication, must be owner or admin).

### Delete Post

**DELETE** `/api/posts/{slug}/`

Delete post (requires authentication, must be owner or admin).

### Publish Post

**POST** `/api/posts/{slug}/publish/`

Publish a draft post.

**Response** (200 OK):
```json
{
  "message": "Post published successfully.",
  "post": {...}
}
```

### Search Posts

**GET** `/api/posts/search/?q={query}`

Full-text search across posts.

## Comment Endpoints

### List Comments

**GET** `/api/comments/`

**Query Parameters**:
- `post`: Filter by post ID
- `status`: Filter by status (PENDING, APPROVED, REJECTED)

### Create Comment

**POST** `/api/comments/`

Create a new comment (requires authentication).

**Request Body**:
```json
{
  "post": 1,
  "content": "Great article!",
  "parent": null  // or parent comment ID for replies
}
```

### Approve Comment

**POST** `/api/comments/{id}/approve/`

Approve a pending comment (admin only).

### Get Pending Comments

**GET** `/api/comments/pending/`

Get all pending comments for moderation (admin only).

## Category & Tag Endpoints

### List Categories

**GET** `/api/categories/`

### Get Category Posts

**GET** `/api/categories/{slug}/posts/`

### List Tags

**GET** `/api/tags/`

### Get Trending Tags

**GET** `/api/tags/trending/`

## Notification Endpoints

### List Notifications

**GET** `/api/notifications/`

Get current user's notifications.

### Get Unread Notifications

**GET** `/api/notifications/unread/`

### Mark as Read

**POST** `/api/notifications/{id}/mark_read/`

### Mark All as Read

**POST** `/api/notifications/mark_all_read/`

## Error Responses

Standard error format:

```json
{
  "error": "Error message description",
  "detail": "Detailed error information"
}
```

**Common Status Codes**:
- `200 OK`: Success
- `201 Created`: Resource created
- `400 Bad Request`: Invalid input
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error

## Rate Limiting

- Anonymous users: 100 requests/hour
- Authenticated users: 1000 requests/hour

## Interactive Documentation

Visit http://localhost:8000/api/docs/ for interactive Swagger UI documentation where you can test all endpoints.
