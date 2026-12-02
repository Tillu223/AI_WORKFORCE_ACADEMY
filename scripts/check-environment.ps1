# AI Workforce Academy - Environment Check Script
# Verifies all required dependencies and configurations

$ErrorActionPreference = "Continue"

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Environment Check" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

$allOk = $true

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found" -ForegroundColor Red
    $allOk = $false
}

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
$nodeVersion = node --version 2>&1
if ($LASTEXITCODE -eq 0) {
    $npmVersion = npm --version 2>&1
    Write-Host "✓ $nodeVersion, npm $npmVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Node.js not found" -ForegroundColor Red
    $allOk = $false
}

# Check Docker
Write-Host "Checking Docker..." -ForegroundColor Yellow
$dockerVersion = docker --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ $dockerVersion" -ForegroundColor Green

    # Check if Docker daemon is running
    $dockerPs = docker ps 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Docker daemon is not running" -ForegroundColor Red
        $allOk = $false
    } else {
        Write-Host "✓ Docker daemon is running" -ForegroundColor Green
    }
} else {
    Write-Host "✗ Docker not found" -ForegroundColor Red
    $allOk = $false
}

# Check Git
Write-Host "Checking Git..." -ForegroundColor Yellow
$gitVersion = git --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ $gitVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Git not found" -ForegroundColor Red
    $allOk = $false
}

# Check environment files
Write-Host ""
Write-Host "Checking configuration files..." -ForegroundColor Yellow

if (Test-Path ".env") {
    Write-Host "✓ Root .env exists" -ForegroundColor Green
} else {
    Write-Host "✗ Root .env not found (copy from .env.example)" -ForegroundColor Yellow
}

if (Test-Path "backend/.env") {
    Write-Host "✓ Backend .env exists" -ForegroundColor Green
} else {
    Write-Host "✗ Backend .env not found (copy from backend/.env.example)" -ForegroundColor Yellow
}

if (Test-Path "frontend/.env.local") {
    Write-Host "✓ Frontend .env.local exists" -ForegroundColor Green
} else {
    Write-Host "✗ Frontend .env.local not found (copy from frontend/.env.example)" -ForegroundColor Yellow
}

# Check Python packages
Write-Host ""
Write-Host "Checking Python environment..." -ForegroundColor Yellow

if (Test-Path "backend/venv") {
    Write-Host "✓ Backend virtual environment exists" -ForegroundColor Green
} else {
    Write-Host "✗ Backend virtual environment not found" -ForegroundColor Yellow
    Write-Host "  Run: python -m venv backend/venv" -ForegroundColor Gray
}

# Check npm packages
Write-Host ""
Write-Host "Checking Node.js environment..." -ForegroundColor Yellow

if (Test-Path "frontend/node_modules") {
    Write-Host "✓ Frontend node_modules exists" -ForegroundColor Green
} else {
    Write-Host "✗ Frontend node_modules not found" -ForegroundColor Yellow
    Write-Host "  Run: cd frontend && npm install" -ForegroundColor Gray
}

# Summary
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
if ($allOk) {
    Write-Host "✓ All checks passed!" -ForegroundColor Green
    Write-Host "================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "You're ready to start development!" -ForegroundColor Green
    Write-Host "Run: .\scripts\start-dev.ps1" -ForegroundColor Cyan
} else {
    Write-Host "✗ Some issues found" -ForegroundColor Red
    Write-Host "================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please fix the issues above and run this check again." -ForegroundColor Yellow
}
Write-Host ""
