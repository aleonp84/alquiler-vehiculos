@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Portal del cliente - 5500
where py >nul 2>nul && (set PY=py) || (set PY=python)
echo Requiere que el backend (1-backend.bat) esté encendido.
start "" cmd /c "timeout /t 2 >nul & start http://127.0.0.1:5500"
%PY% -m http.server 5500 --bind 127.0.0.1 -d cliente-js
pause
