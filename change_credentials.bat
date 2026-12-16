@echo off
echo ===================================================
echo Change PC Screen-to-NVR Credentials
echo ===================================================

if not exist "venv\Scripts\activate" (
    echo Python virtual environment not found. Please run install.bat first.
    pause
    exit /b
)

call venv\Scripts\activate
python setup_credentials.py

echo.
echo ===================================================
echo NOTE: To apply these new credentials, you must restart the agent!
echo Please double-click 'stop.bat' and then double-click 'run.bat'.
echo ===================================================
pause
