@echo off
title AI Gaming Clips Studio - Setup Installer
color 0D

echo =====================================================================
echo                AI GAMING CLIPS STUDIO - SYSTEM SETUP                 
echo =====================================================================
echo.

cd /d "%~dp0"

echo [1/4] Checking Python environment...
python --version
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.11 or 3.12.
    pause
    exit /b 1
)

echo.
echo [2/4] Installing Backend AI and Video dependencies...
pip install -r backend\requirements.txt
pip install imageio-ffmpeg

echo.
echo [3/4] Checking Node.js environment & installing Frontend packages...
call node -v >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found. Please install Node.js (v18+).
    pause
    exit /b 1
)
cd frontend
call npm install
echo Building production UI bundle...
call npm run build
cd ..

echo.
echo [4/4] Checking Ollama & Moondream 1.8B...
where ollama >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Ollama is installed. Pulling Moondream 1.8B model...
    ollama pull moondream
) else (
    echo [NOTICE] Ollama not detected. If you want local visual AI understanding,
    echo install Ollama from https://ollama.com and run 'ollama pull moondream'.
    echo The studio will use heuristic OpenCV visual motion analysis as fallback.
)

echo.
echo =====================================================================
echo                      SETUP COMPLETED SUCCESSFULLY!                  
echo     Run start.bat to launch AI Gaming Clips Studio.                 
echo =====================================================================
pause
