@echo off
chcp 65001 >nul
cd /d "%~dp0"

where py >nul 2>nul && (set PY=py) || (set PY=python)
where php >nul 2>nul || (echo Falta instalar PHP 8 y agregarlo al PATH. & pause & exit /b)

if not exist backend-python\.env (
    echo Falta el archivo backend-python\.env con la clave de Supabase.
    pause & exit /b
)

if not exist backend-python\.venv\Scripts\python.exe (
    echo Instalando dependencias del backend, solo la primera vez...
    %PY% -m venv backend-python\.venv
    backend-python\.venv\Scripts\python.exe -m pip install -q -r backend-python\requirements.txt
)

start "API - 8000" cmd /k "cd backend-python && .venv\Scripts\python.exe -m uvicorn main:app --port 8000"
start "Portal PHP - 8080" cmd /k "php -S 127.0.0.1:8080 -t portal-php"
start "Portal cliente - 5500" cmd /k "%PY% -m http.server 5500 --bind 127.0.0.1 -d cliente-js"

timeout /t 6 >nul
start http://127.0.0.1:5500
start http://127.0.0.1:8080
