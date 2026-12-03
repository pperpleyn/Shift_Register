@echo off
rem Builds dist-out\cai-dist.zip - the package you hand to other computers.
cd /d "%~dp0\.."
docker compose build || exit /b 1
docker pull mariadb:11 || exit /b 1
if exist dist-out rmdir /s /q dist-out
mkdir dist-out\cai-dist
docker save cai-web:1.0 mariadb:11 -o dist-out\cai-dist\cai-images.tar || exit /b 1
copy dist\* dist-out\cai-dist\ >nul
tar -a -c -f dist-out\cai-dist.zip -C dist-out cai-dist
echo.
echo Created dist-out\cai-dist.zip
