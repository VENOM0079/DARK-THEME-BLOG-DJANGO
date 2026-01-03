# Deployment Guide

Guide for deploying the Django Blog Application to production.

## Pre-Deployment Checklist

### Security
- [ ] Set `DEBUG=False` in production
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Enable HTTPS/SSL
- [ ] Set `SECURE_SSL_REDIRECT=True`
- [ ] Set `SESSION_COOKIE_SECURE=True`
- [ ] Set `CSRF_COOKIE_SECURE=True`
- [ ] Review CORS settings
- [ ] Configure secure database password
- [ ] Set up firewall rules

### Database
- [ ] Backup database
- [ ] Run migrations
- [ ] Create superuser account
- [ ] Configure PostgreSQL for production
- [ ] Set up automated backups

### Static Files
- [ ] Run `collectstatic`
- [ ] Configure CDN (optional)
- [ ] Set up media file storage (AWS S3, etc.)

### Email
- [ ] Configure production SMTP settings
- [ ] Test email delivery
- [ ] Set up email templates

### Monitoring
- [ ] Set up error logging (Sentry, etc.)
- [ ] Configure application monitoring
- [ ] Set up uptime monitoring

## Docker Deployment

### 1. Prepare Environment

Create production `.env` file:

```bash
# Security
SECRET_KEY=<generate-strong-secret-key>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=blogdb_prod
DB_USER=bloguser_prod
DB_PASSWORD=<strong-password>
DB_HOST=db
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=<app-password>
DEFAULT_FROM_EMAIL=noreply@yourdomain.com

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True

# Celery
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

### 2. Update docker-compose.yml for Production

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=${DB_NAME}
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    restart: always

  redis:
    image: redis:7-alpine
    restart: always

  web:
    build: .
    command: gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: always

  celery:
    build: .
    command: celery -A config worker --loglevel=info
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: always

  celery-beat:
    build: .
    command: celery -A config beat --loglevel=info
    env_file:
      - .env
    depends_on:
      - db
      - redis
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/staticfiles
      - media_volume:/mediafiles
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - web
    restart: always

volumes:
  postgres_data:
  static_volume:
  media_volume:
```

### 3. Nginx Configuration

Create `nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream django {
        server web:8000;
    }

    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl;
        server_name yourdomain.com www.yourdomain.com;

        ssl_certificate /etc/nginx/ssl/cert.pem;
        ssl_certificate_key /etc/nginx/ssl/key.pem;

        client_max_body_size 10M;

        location / {
            proxy_pass http://django;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        location /static/ {
            alias /staticfiles/;
        }

        location /media/ {
            alias /mediafiles/;
        }
    }
}
```

### 4. Deploy

```bash
# Build and start services
docker-compose up -d --build

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

## Cloud Platform Deployment

### AWS EC2

1. Launch EC2 instance (Ubuntu 22.04)
2. Install Docker and Docker Compose
3. Clone repository
4. Configure security groups (ports 80, 443)
5. Set up RDS for PostgreSQL
6. Configure ElastiCache for Redis
7. Set up S3 for media files
8. Configure Route 53 for DNS
9. Use AWS Certificate Manager for SSL

### DigitalOcean

1. Create Droplet (Ubuntu 22.04)
2. Install Docker
3. Configure managed PostgreSQL database
4. Set up managed Redis
5. Use Spaces for media storage
6. Configure domain and SSL

### Heroku

1. Install Heroku CLI
2. Create new app: `heroku create your-blog-app`
3. Add PostgreSQL: `heroku addons:create heroku-postgresql:hobby-dev`
4. Add Redis: `heroku addons:create heroku-redis:hobby-dev`
5. Configure environment variables
6. Deploy: `git push heroku main`
7. Run migrations: `heroku run python manage.py migrate`

## Environment-Specific Settings

### Production Settings

Update `config/settings.py` to include production-specific settings:

```python
# Use environment-specific settings
if not DEBUG:
    # Logging
    LOGGING = {
        'version': 1,
        'handlers': {
            'file': {
                'class': 'logging.FileHandler',
                'filename': '/var/log/django/error.log',
            },
        },
        'loggers': {
            'django': {
                'handlers': ['file'],
                'level': 'ERROR',
            },
        },
    }
    
    # Static files storage (use S3 or CDN)
    # AWS_ACCESS_KEY_ID = env('AWS_ACCESS_KEY_ID')
    # AWS_SECRET_ACCESS_KEY = env('AWS_SECRET_ACCESS_KEY')
    # AWS_STORAGE_BUCKET_NAME = env('AWS_STORAGE_BUCKET_NAME')
    # DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
```

## Monitoring & Maintenance

### Set Up Sentry for Error Tracking

```bash
pip install sentry-sdk
```

Add to `settings.py`:

```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
)
```

### Database Backups

Set up automated PostgreSQL backups:

```bash
# Create backup script
pg_dump -U bloguser blogdb > backup_$(date +%Y%m%d_%H%M%S).sql

# Schedule with cron
0 2 * * * /path/to/backup_script.sh
```

### Log Rotation

Configure logrotate for Django logs:

```
/var/log/django/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
}
```

## Performance Optimization

1. **Enable caching**: Redis is already configured
2. **Database optimization**: Add indexes, optimize queries
3. **CDN**: Serve static files through CDN
4. **Image optimization**: Already handled by utils
5. **Gzip compression**: Enable in Nginx
6. **Database connection pooling**: Use pgbouncer

## Troubleshooting

### Common Issues

**Static files not loading**:
```bash
docker-compose exec web python manage.py collectstatic --noinput
```

**Database connection errors**:
- Check PostgreSQL is running
- Verify credentials in `.env`
- Check firewall rules

**Celery tasks not running**:
- Verify Redis is running
- Check Celery worker logs: `docker-compose logs celery`

## Security Hardening

1. Keep dependencies updated
2. Use strong passwords
3. Enable two-factor authentication
4. Regular security audits
5. Monitor for suspicious activity
6. Set up WAF (Web Application Firewall)
7. Implement rate limiting
8. Regular backups

## Continuous Deployment

Set up CI/CD pipeline with GitHub Actions, GitLab CI, or Jenkins for:
- Automated testing
- Code quality checks
- Automated deployments
- Database migrations
- Cache clearing

---

For support, contact [your-support-email]
