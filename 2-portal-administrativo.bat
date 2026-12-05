@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Portal administrativo - 8080
where php >nul 2>nul || (echo Falta instalar PHP 8 y agregarlo al PATH. & pause & exit /b)
echo Requiere que el backend (1-backend.bat) esté encendido.
start "" cmd /c "timeout /t 2 >nul & start http://127.0.0.1:8080"
php -S 127.0.0.1:8080 -t portal-php
pause
