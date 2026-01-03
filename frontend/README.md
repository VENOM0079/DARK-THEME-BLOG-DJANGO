# Frontend - Modern Blog Application

A beautiful, responsive frontend for the Django Blog Application built with vanilla HTML, CSS, and JavaScript.

## 🎨 Features

- **Modern UI/UX**: Professional design with gradients, shadows, and smooth animations
- **Dark Mode**: Toggle between light and dark themes
- **Fully Responsive**: Works perfectly on desktop, tablet, and mobile
- **API Integration**: Connects to Django REST API
- **Authentication**: Login and registration with JWT tokens
- **Real-time Updates**: Dynamic content loading
- **Optimized Performance**: Fast loading and smooth interactions

## 📁 Structure

```
frontend/
├── index.html          # Homepage
├── post.html           # Blog post detail page
├── css/
│   ├── style.css       # Main styles
│   └── post.css        # Post page specific styles
└── js/
    ├── api.js          # API helper functions
    ├── main.js         # Main JavaScript
    └── post.js         # Post page JavaScript
```

## 🚀 Getting Started

### 1. Prerequisites

Make sure your Django backend is running:
```bash
cd C:\Users\dell\.gemini\antigravity\scratch\django-blog-app
docker-compose up
```

The backend should be accessible at `http://localhost:8000`

### 2. Serve the Frontend

You have several options:

#### Option A: Python HTTP Server
```bash
cd frontend
python -m http.server 3000
```

Then open: http://localhost:3000

#### Option B: Live Server (VS Code Extension)
1. Install "Live Server" extension in VS Code
2. Right-click `index.html` → "Open with Live Server"

#### Option C: Any Web Server
Serve the `frontend` directory with any web server (nginx, Apache, etc.)

### 3. Configure CORS (Important!)

Make sure CORS is properly configured in Django backend (`backend/config/settings.py`):

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5500",  # Live Server default port
]
```

Update the Docker containers:
```bash
docker-compose restart web
```

## 🎯 Usage

### Homepage (index.html)
- Browse featured and recent posts
- Filter posts by category
- Click on trending tags
- Subscribe to newsletter
- Login/Register

### Post Detail (post.html)
- Read full article
- View author information
- See related posts
- Leave comments (requires login)
- Share on social media

### Authentication
- Click "Login" or "Sign Up" buttons in navigation
- Enter credentials
- JWT token is stored in localStorage
- Authenticated users can comment

## 🔧 API Configuration

The API base URL is configured in `js/api.js`:

```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

If your backend is on a different URL, update this constant.

## 🎨 Customization

### Colors
Edit CSS variables in `css/style.css`:

```css
:root {
    --primary: #3B82F6;      /* Main blue color */
    --secondary: #8B5CF6;    /* Purple accent */
    --accent: #06B6D4;       /* Cyan accent */
    ...
}
```

### Fonts
Change in `css/style.css`:

```css
:root {
    --font-sans: 'Inter', sans-serif;
}
```

## 📱 Responsive Breakpoints

- **Desktop**: > 1024px
- **Tablet**: 768px - 1024px
- **Mobile**: < 768px

## 🌙 Dark Mode

Dark mode is implemented via CSS variables and `data-theme` attribute:

- Toggle with theme button in navigation
- Preference saved in localStorage
- Auto-loads on page refresh

## ✨ Key Features Explained

### Dynamic Content Loading
- Posts are fetched from Django API on page load
- Filtering and search update content dynamically
- Pagination with "Load More" button

### Authentication Flow
1. User clicks Login/Register
2. Modal appears with form
3. Form submitted to API
4. JWT tokens stored in localStorage
5. UI updates to show logged-in state

### Comments System
1. Requires authentication
2. Submitted comments go to moderation
3. Only approved comments display
4. Real-time update after submission

## 🐛 Troubleshooting

### CORS Errors
**Problem**: "Access-Control-Allow-Origin" error in console

**Solution**: 
1. Add your frontend URL to `CORS_ALLOWED_ORIGINS` in Django settings
2. Restart backend: `docker-compose restart web`

### API Connection Failed
**Problem**: Cannot fetch data from API

**Solution**:
1. Verify backend is running: http://localhost:8000/api/
2. Check API_BASE_URL in `js/api.js`
3. Check browser console for errors

### Login Not Working
**Problem**: Login button doesn't work

**Solution**:
1. Create a superuser first: `docker-compose exec web python manage.py createsuperuser`
2. Check browser console for errors
3. Verify API endpoint: `POST http://localhost:8000/api/auth/login/`

### No Posts Showing
**Problem**: Homepage shows "No posts available"

**Solution**:
1. Create posts via Django admin: http://localhost:8000/admin/
2. Make sure posts are marked as "PUBLISHED"
3. Check browser console for API errors

## 📄 Pages Overview

### index.html
- Hero section with call-to-action
- Trending tags cloud
- Featured posts grid
- Recent posts with filtering
- Newsletter signup
- Footer with links

### post.html
- Full-width header with post meta
- Article content with formatting
- Tags and share buttons
- Comments section
- Author sidebar card
- Related posts

## 🎉 Next Steps

1. **Create Content**: Add posts via Django admin
2. **Test Features**: Try login, commenting, filtering
3. **Customize Design**: Adjust colors, fonts to your brand
4. **Add More Pages**: Create About, Categories, Search pages
5. **Deploy**: Host on Netlify, Vercel, or GitHub Pages

## 🔗 Useful Links

- **Backend API**: http://localhost:8000/api/
- **API Docs**: http://localhost:8000/api/docs/
- **Django Admin**: http://localhost:8000/admin/

## 📞 Support

For issues or questions:
1. Check browser console for errors
2. Verify backend is running
3. Check CORS configuration
4. Review API documentation

---

**Built with** ❤️ **using vanilla HTML, CSS, and JavaScript**
