@echo off
echo ========================================
echo    Employee Management System
echo    Starting Backend and Frontend Servers
echo ========================================
echo.

echo [1/3] Starting Flask Backend Server...
cd /d "%~dp0backend"
start "Backend Server" cmd /k "python app.py"
echo ✓ Backend starting on http://127.0.0.1:5001
echo.

timeout /t 3 /nobreak > nul

echo [2/3] Starting Django Frontend Server...
cd /d "%~dp0frontend"
start "Frontend Server" cmd /k "python manage.py runserver"
echo ✓ Frontend starting on http://127.0.0.1:8000
echo.

timeout /t 2 /nobreak > nul

echo [3/3] Opening Application in Browser...
start http://127.0.0.1:8000
echo ✓ Application opened in default browser
echo.

echo ========================================
echo    🚀 Employee Management System Ready!
echo ========================================
echo.
echo Login Credentials:
echo   Admin:   admin / admin123
echo 
echo.
echo Press any key to close this window...
pause > nul
