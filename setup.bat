@echo off
REM Setup script for Screen Color LED Sync System
REM This script installs all required Python packages

echo.
echo ====================================
echo Screen Color LED Sync - Setup Script
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from python.org
    pause
    exit /b 1
)

echo [OK] Python is installed
echo.

REM Check pip
echo Checking pip...
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] pip is not available
    pause
    exit /b 1
)

echo [OK] pip is available
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing required packages...
echo This may take a few minutes...
echo.

REM Install packages from requirements.txt
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [ERROR] Installation failed!
    echo Please check your internet connection and try again.
    pause
    exit /b 1
)

echo.
echo ====================================
echo [OK] Installation Complete!
echo ====================================
echo.
echo Next steps:
echo 1. Flash ESP32_LED_Control.ino to your ESP32
echo 2. Connect ESP32 to USB
echo 3. Run: python main.py
echo.

pause
