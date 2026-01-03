#!/bin/bash
# Startup script for Django blog application

echo "🚀 Starting Django Blog Application Setup..."

echo ""
echo "Step 1: Starting Docker containers..."
docker-compose up -d --build

echo ""
echo "Step 2: Waiting for database to be ready..."
sleep 15

echo ""
echo "Step 3: Creating migrations..."
docker-compose exec web python manage.py makemigrations

echo ""
echo "Step 4: Running migrations..."
docker-compose exec web python manage.py migrate

echo ""
echo "Step 5: Creating superuser..."
echo "Please enter your admin credentials:"
docker-compose exec web python manage.py createsuperuser

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 Access your application:"
echo "   API Documentation: http://localhost:8000/api/docs/"
echo "   Admin Panel: http://localhost:8000/admin/"
echo "   API Endpoints: http://localhost:8000/api/"
