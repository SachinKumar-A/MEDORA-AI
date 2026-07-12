@echo off
REM ============================================================
REM   MEDORA AI - one-click launcher
REM   Double-click this file to start the platform.
REM ============================================================
title MEDORA AI Server
cd /d "%~dp0"

echo.
echo   ==========================================================
echo      MEDORA AI  -  Smart Medical Intelligence Platform
echo   ==========================================================
echo.

REM --- Check Python is available ---
python --version >nul 2>&1
if errorlevel 1 (
    echo   [ERROR] Python is not installed or not on PATH.
    echo   Install Python 3.10+ from https://python.org and try again.
    echo.
    pause
    exit /b 1
)

REM --- Install/verify dependencies (quiet; only prints if it does work) ---
echo   Checking dependencies...
python -c "import flask, flask_sqlalchemy, flask_wtf, flask_limiter, dotenv, openpyxl, PyPDF2" >nul 2>&1
if errorlevel 1 (
    echo   Installing required packages ^(first run only^)...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo   [ERROR] Dependency install failed. See messages above.
        pause
        exit /b 1
    )
) else (
    echo   All dependencies present.
)

REM --- Warn if .env is missing ---
if not exist ".env" (
    echo.
    echo   [WARNING] No .env file found - AI features will run in offline/mock mode.
    echo   Copy .env.example to .env and add your API keys for full functionality.
    echo.
)

echo.
echo   Starting server...
echo   ----------------------------------------------------------
echo     Open in your browser:  http://127.0.0.1:5001
echo     Press Ctrl+C in this window to stop the server.
echo   ----------------------------------------------------------
echo.

REM --- Open the browser after a short delay, then run the server ---
start "" /b cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5001"

python run.py

echo.
echo   Server stopped.
pause
