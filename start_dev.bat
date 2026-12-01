@echo off
title AI Gaming Clips Studio (Dev Mode)
color 0B

echo =====================================================================
echo           AI GAMING CLIPS STUDIO - DEVELOPER HOT-RELOAD MODE        
echo =====================================================================
echo.

cd /d "%~dp0"

:: Start Ollama if present
where ollama >nul 2>&1
if %errorlevel% equ 0 (
    start /b ollama serve >nul 2>&1
)

:: Start Backend in new window
echo [DEV] Starting FastAPI backend on http://127.0.0.1:8000 ...
start "Studio Backend (FastAPI)" cmd /k "cd backend && python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload"

:: Start Frontend Vite in current window
echo [DEV] Starting Vite React frontend on http://127.0.0.1:5173 ...
timeout /t 2 /nobreak >nul
start http://localhost:5173
cd frontend
npm run dev
