@echo off
setlocal

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found on PATH.
    echo Install Python or add it to PATH, then run this file again.
    pause
    exit /b 1
)

python launchcontrol_app.py

if errorlevel 1 (
    echo.
    echo LaunchControl exited with an error.
    pause
    exit /b 1
)

endlocal
