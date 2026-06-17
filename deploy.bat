@echo off
echo ===============================================
echo   LinguaM - Production Deployment Script
echo ===============================================

:: Check if Docker is available
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed or not running.
    echo.
    echo Please install Docker Desktop from:
    echo   https://www.docker.com/products/docker-desktop/
    echo.
    echo After installation, re-run this script.
    pause
    exit /b 1
)

echo [OK] Docker found.
docker --version

echo.
echo [1/3] Building and starting all services...
docker compose up -d --build

echo.
echo [2/3] Waiting for services to become healthy...
timeout /t 30 /nobreak >nul

echo.
echo [3/3] Checking service status...
docker compose ps

echo.
echo ===============================================
echo   LinguaM is now running!
echo ===============================================
echo.
echo   Frontend:  http://localhost
echo   Backend:   http://localhost:5000/api/health
echo   Ollama:    http://localhost:11434
echo   ChromaDB:  http://localhost:8000
echo.
echo To view logs:  docker compose logs -f
echo To stop:       docker compose down
echo ===============================================
pause
