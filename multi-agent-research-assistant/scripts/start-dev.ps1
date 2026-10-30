# Multi-Agent Research Assistant — Windows Development Launcher
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  Starting Multi-Agent Research Assistant (Dev Mode)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$backendDir = Join-Path $PSScriptRoot "..\backend"
$frontendDir = Join-Path $PSScriptRoot "..\frontend"

Write-Host "`n[1/2] Launching FastAPI Backend (http://localhost:8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendDir'; .\.venv\Scripts\uvicorn app.main:app --reload --port 8000"

Write-Host "[2/2] Launching React Vite Frontend (http://localhost:5173)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendDir'; npm run dev"

Write-Host "`nBoth services launched in background terminals!" -ForegroundColor Green
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Web Application:   http://localhost:5173" -ForegroundColor Cyan
