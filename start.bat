@echo off
chcp 65001 > nul
echo ========================================
echo   Lazy Bravo - Auto Start Script
echo ========================================
echo.

echo [1/3] Checking backend...
cd /d "%~dp0"
if not exist "app.py" (
    echo Error: app.py not found
    pause
    exit /b 1
)
echo Backend check passed
echo.

echo [2/3] Checking frontend...
if not exist "frontend\package.json" (
    echo Error: frontend package.json not found
    pause
    exit /b 1
)
echo Frontend check passed
echo.

echo [3/3] Starting services...
echo.
echo Starting backend (port 5000)...
start "Lazy Bravo - Backend" cmd /k "cd /d %~dp0 && python app.py"

timeout /t 2 /nobreak > nul

echo Starting frontend (port 5173/5174)...
start "Lazy Bravo - Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo   Services Started!
echo ========================================
echo.
echo Backend: http://localhost:5000
echo Frontend: http://localhost:5173 (or 5174)
echo.
echo Press any key to close this window
pause > nul