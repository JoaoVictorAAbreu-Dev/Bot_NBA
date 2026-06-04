@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\activate.bat" (
  py -3 -m venv .venv
  if errorlevel 1 (
    python -m venv .venv
  )
)

call ".venv\Scripts\activate.bat"
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

start "Bot NBA Dashboard" /b python -m uvicorn src.webapp:app --reload --host 127.0.0.1 --port 8000
timeout /t 2 /nobreak >nul
python -m src.bot
