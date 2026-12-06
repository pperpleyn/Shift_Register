@echo off
rem One-click setup for Windows. Creates .env with random passwords, then builds and starts the app.
cd /d "%~dp0"

where docker >nul 2>nul || (echo Docker is not installed. Install Docker Desktop from https://www.docker.com/products/docker-desktop/ and run this again. & pause & exit /b 1)
docker info >nul 2>nul || (echo Docker is installed but not running. Open Docker Desktop, wait until it says it is running, then run this again. & pause & exit /b 1)

powershell -NoProfile -ExecutionPolicy Bypass -File scripts\make-env.ps1 || (pause & exit /b 1)

echo Building and starting the app. The first run takes a few minutes...
docker compose up -d --build || (pause & exit /b 1)

set TEACHERCODE=
for /f "tokens=2 delims==" %%a in ('findstr /b "CAI_TEACHER_CODE=" .env') do set TEACHERCODE=%%a
echo.
echo Done. Open http://localhost:5000   The very first start can take another minute.
if defined TEACHERCODE echo Teacher sign-up code: %TEACHERCODE%   also saved in .env
echo Stop: docker compose down      Logs: docker compose logs -f web
pause
