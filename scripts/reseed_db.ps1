# reseed_db.ps1
# Wipes the database and recreates it with fresh semantic data.
# Uses Docker Compose volumes for a clean reset.

Write-Host "Reseeding Aegis Development Environment (Docker Mode)..." -ForegroundColor Cyan

# 1. Stop and remove volumes
Write-Host "Stopping containers and wiping database volumes..." -ForegroundColor Yellow
docker compose down -v

# 2. Restart environment
Write-Host "Restarting environment..." -ForegroundColor Cyan
docker compose up -d

Write-Host "`nReseed Complete." -ForegroundColor Green
Write-Host "API:      http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Yellow
Write-Host "Note: Seeding happens automatically during API startup." -ForegroundColor Blue
