# run_tests.ps1
# Runs all project tests INSIDE the Docker container.
# This ensures a consistent environment for verification.

Write-Host "Executing Tests inside Aegis Container..." -ForegroundColor Cyan

# Check if container is running
$containerId = docker ps -q --filter "name=aegis-os-api"
if (-not $containerId) {
    Write-Host "Error: aegis-os-api container is not running." -ForegroundColor Red
    Write-Host "Please start the stack first with .\scripts\run_docker.ps1" -ForegroundColor Yellow
    exit 1
}

docker exec -it aegis-os-api pytest tests -v
