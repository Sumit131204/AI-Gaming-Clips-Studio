@echo off
title AI Gaming Clips Studio - Launcher
color 0A

echo =====================================================================
echo                AI GAMING CLIPS STUDIO - GTA VI EDITION               
echo        Autonomous AI Gameplay Highlight Extractor & Shorts Studio   
echo =====================================================================
echo.

cd /d "%~dp0"

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in system PATH.
    echo Please install Python 3.11+ and try again.
    pause
    exit /b 1
)

:: Check for Ollama (optional, background start)
where ollama >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Ollama detected. Ensuring Ollama service is active...
    start /b ollama serve >nul 2>&1
) else (
    echo [NOTICE] Ollama not found in PATH. Visual AI will use fast OpenCV heuristic analysis.
    echo To enable Moondream 1.8B: install Ollama and run 'ollama pull moondream'.
)

:: Open browser after 2 seconds
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://localhost:8000"

:: Start FastAPI Backend Server (Serves API + Built Studio Frontend on port 8000)
echo.
echo [STUDIO] Launching AI Gaming Clips Studio on http://127.0.0.1:8000 ...
echo [STUDIO] Press CTRL+C to stop the studio.
echo.

cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000

pause
