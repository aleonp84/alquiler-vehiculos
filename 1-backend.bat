@echo off
chcp 65001 >nul
cd /d "%~dp0backend-python"
title API - 8000
where py >nul 2>nul && (set PY=py) || (set PY=python)
if not exist .env (echo Falta el archivo backend-python\.env con la clave de Supabase. & pause & exit /b)
if not exist .venv\Scripts\python.exe (
    echo Instalando dependencias, solo la primera vez...
    %PY% -m venv .venv
    .venv\Scripts\python.exe -m pip install -q -r requirements.txt
)
start "" cmd /c "timeout /t 5 >nul & start http://127.0.0.1:8000/docs"
.venv\Scripts\python.exe -m uvicorn main:app --port 8000
pause
