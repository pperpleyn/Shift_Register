@echo off
cd /d "%~dp0"
where docker >nul 2>nul || (echo Docker is not installed or not running. Install Docker Desktop first. & pause & exit /b 1)
if not exist .env (
  copy .env.example .env >nul
  echo First run: fill in the passwords and secret key, save, then close Notepad.
  notepad .env
)
echo Loading images (first run takes a minute)...
docker load -i cai-images.tar || (pause & exit /b 1)
docker compose up -d || (pause & exit /b 1)
echo.
echo Done. Open http://localhost:5000
echo Stop:  docker compose down      Logs: docker compose logs -f web
pause
