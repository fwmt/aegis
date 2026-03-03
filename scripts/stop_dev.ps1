# stop_dev.ps1
# Stops the entire Aegis OS development environment.

Write-Host "Stopping Aegis Development Environment..." -ForegroundColor Cyan

# 1. Stop Docker Compose
if (Get-Command docker -ErrorAction SilentlyContinue) {
    Write-Host "Stopping Docker containers..." -ForegroundColor Yellow
    docker compose down
}

Write-Host "`nEnvironment Cleanup Complete." -ForegroundColor Green
