# AI Workforce Academy - Development Start Script
# Starts all services for local development

$ErrorActionPreference = "Stop"

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting AI Workforce Academy" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Start Docker containers
Write-Host "Starting Docker containers..." -ForegroundColor Yellow
docker-compose up -d

Write-Host "Waiting for services to be ready..." -ForegroundColor Gray
Start-Sleep -Seconds 3

# Check containers
$postgresHealthy = $false
$maxRetries = 30
$retries = 0

while (-not $postgresHealthy -and $retries -lt $maxRetries) {
    $healthCheck = docker exec aiwa-postgres pg_isready -U postgres 2>&1
    if ($LASTEXITCODE -eq 0) {
        $postgresHealthy = $true
        Write-Host "✓ PostgreSQL is ready" -ForegroundColor Green
    } else {
        Write-Host "." -NoNewline -ForegroundColor Gray
        Start-Sleep -Seconds 1
        $retries++
    }
}

if (-not $postgresHealthy) {
    Write-Host "✗ PostgreSQL failed to start" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Services Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "Opening new terminals for services..." -ForegroundColor Yellow
Write-Host ""

# Note: These should be run in separate terminal windows
Write-Host "Start Backend Server (Backend Terminal):" -ForegroundColor Green
Write-Host "cd backend" -ForegroundColor Gray
Write-Host ". venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Gray
Write-Host ""

Write-Host "Start Frontend Server (Frontend Terminal):" -ForegroundColor Green
Write-Host "cd frontend" -ForegroundColor Gray
Write-Host "npm run dev" -ForegroundColor Gray
Write-Host ""

Write-Host "================================" -ForegroundColor Green
Write-Host "Services Running:" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""
Write-Host "PostgreSQL: localhost:5432" -ForegroundColor Cyan
Write-Host "PgAdmin: http://localhost:5050" -ForegroundColor Cyan
Write-Host "Redis: localhost:6379" -ForegroundColor Cyan
Write-Host ""
Write-Host "Frontend will be at: http://localhost:3000" -ForegroundColor Green
Write-Host "Backend will be at: http://localhost:8000" -ForegroundColor Green
Write-Host "API Docs will be at: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
