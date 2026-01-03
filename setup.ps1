# PowerShell setup script for Django blog application

Write-Host "🚀 Starting Django Blog Application Setup..." -ForegroundColor Cyan

Write-Host ""
Write-Host "Step 1: Starting Docker containers..." -ForegroundColor Yellow
docker-compose up -d --build

Write-Host ""
Write-Host "Step 2: Waiting for database to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

Write-Host ""
Write-Host "Step 3: Creating migrations..." -ForegroundColor Yellow
docker-compose exec web python manage.py makemigrations

Write-Host ""
Write-Host "Step 4: Running migrations..." -ForegroundColor Yellow
docker-compose exec web python manage.py migrate

Write-Host ""
Write-Host "Step 5: Creating superuser..." -ForegroundColor Yellow
Write-Host "Please enter your admin credentials:" -ForegroundColor Green
docker-compose exec web python manage.py createsuperuser

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Access your application:" -ForegroundColor Cyan
Write-Host "   API Documentation: http://localhost:8000/api/docs/" -ForegroundColor White
Write-Host "   Admin Panel: http://localhost:8000/admin/" -ForegroundColor White
Write-Host "   API Endpoints: http://localhost:8000/api/" -ForegroundColor White
