# run_docker.ps1
# Starts the entire Aegis OS dev stack in Docker.
# Zero local dependencies required.

Write-Host "Starting Aegis OS Dockerized Dev Environment..." -ForegroundColor Cyan

# 1. Cleanup existing local processes if any
Write-Host "Cleaning up host ports..." -ForegroundColor Yellow
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
Get-NetTCPConnection -LocalPort 5433 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }

# 2. Launch Docker Compose
Write-Host "Building and launching containers..." -ForegroundColor Cyan
docker compose up -d --build

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nEnvironment is UP!" -ForegroundColor Green
    Write-Host "------------------------------------------------" -ForegroundColor Cyan
    Write-Host "Frontend:    http://localhost:3000" -ForegroundColor Yellow
    Write-Host "API/Docs:    http://localhost:8000/docs" -ForegroundColor Yellow
    Write-Host "Database:    localhost:5433 (user=postgres, pass=postgres)" -ForegroundColor Yellow
    Write-Host "------------------------------------------------" -ForegroundColor Cyan
    Write-Host "Tip: Frontend may take a minute to install dependencies inside Docker on first run." -ForegroundColor Blue
}
else {
    Write-Host "Failed to start Docker Compose. Please check if Docker Desktop is running." -ForegroundColor Red
}
