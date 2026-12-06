@echo off
rem Builds dist-out\cai-dist.zip - the package you hand to other computers.
cd /d "%~dp0\.."
docker compose build || exit /b 1
docker pull mariadb:11 || exit /b 1
if exist dist-out rmdir /s /q dist-out
mkdir dist-out\cai-dist
docker save cai-web:latest mariadb:11 -o dist-out\cai-dist\cai-images.tar || exit /b 1
copy dist\start.bat dist-out\cai-dist\ >nul
copy dist\start.sh dist-out\cai-dist\ >nul
copy dist\README.txt dist-out\cai-dist\ >nul
copy dist\docker-compose.yml dist-out\cai-dist\ >nul
copy scripts\make-env.ps1 dist-out\cai-dist\ >nul
copy scripts\make-env.sh dist-out\cai-dist\ >nul
tar -a -c -f dist-out\cai-dist.zip -C dist-out cai-dist
echo.
echo Created dist-out\cai-dist.zip
