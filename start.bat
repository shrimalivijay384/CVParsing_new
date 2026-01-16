@echo off
REM CV Parsing System - Quick Start Script for Windows

setlocal enabledelayedexpansion

echo ================================
echo CV Parsing System - Quick Start
echo ================================
echo.

REM Check Python version
echo [1/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo. ❌ Python is not installed or not in PATH
    echo    Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✓ Python %PYTHON_VERSION% found
echo.

REM Create virtual environment if it doesn't exist
echo [2/5] Setting up virtual environment...
if not exist "venv" (
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install dependencies
echo [3/5] Installing dependencies...
pip install -q -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ Dependencies installed
echo.

REM Check for API key
echo [4/5] Checking Gemini API Key...
if "!GEMINI_API_KEY!"=="" (
    echo ⚠️  GEMINI_API_KEY environment variable is not set
    echo    Please set it before running the application:
    echo.
    echo    set GEMINI_API_KEY=your-api-key-here
    echo.
    echo    Get your free API key from: https://makersuite.google.com/app/apikey
    echo.
    set /p continue="Continue anyway? (y/n) "
    if /i not "!continue!"=="y" exit /b 1
) else (
    echo ✓ API key is set
)
echo.

REM Create uploads directory if it doesn't exist
echo [5/5] Preparing application...
if not exist "uploads" mkdir uploads
echo ✓ Application ready
echo.

echo ================================
echo Starting CV Parsing System...
echo ================================
echo.
echo 🚀 Application will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run the application
python run.py

pause
