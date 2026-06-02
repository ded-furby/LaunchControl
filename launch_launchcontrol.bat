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

echo Checking Python dependencies...
python -c "import matplotlib, numpy" >nul 2>nul
if errorlevel 1 (
    echo Installing required Python packages...
    python -m pip install --upgrade pip
    python -m pip install matplotlib numpy
    if errorlevel 1 (
        echo.
        echo Failed to install required Python packages.
        echo Try running this manually:
        echo python -m pip install matplotlib numpy
        pause
        exit /b 1
    )
)

python launchcontrol_app.py

if errorlevel 1 (
    echo.
    echo LaunchControl exited with an error.
    pause
    exit /b 1
)

endlocal
