@echo off
REM Simple script to run the Competitor Analysis Dashboard on Windows

echo 🎯 Starting Competitor Analysis Dashboard...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python first.
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo ⚠️ Warning: .env file not found!
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo ⚠️ Please edit .env and add your ANTHROPIC_API_KEY before running the dashboard.
    echo Then run this script again.
    pause
    exit /b 1
)

REM Check if dependencies are installed
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo 📦 Installing required packages...
    pip install -r requirements.txt
    echo ✅ Packages installed!
    echo.
)

REM Run the dashboard
echo 🚀 Launching dashboard...
echo 📊 Dashboard will open in your browser at http://localhost:8501
echo.
echo Press Ctrl+C to stop the dashboard
echo.

streamlit run dashboard.py
