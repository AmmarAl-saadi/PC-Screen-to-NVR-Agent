@echo off
echo ===================================================
echo PC Screen-to-NVR Streaming Agent Setup
echo ===================================================

:: Check for Administrative Privileges (required for Firewall)
net session >nul 2>&1
if %errorLevel% NEQ 0 (
    echo [INFO] Requesting Administrative Privileges for Firewall setup...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)
:: Ensure working directory is correct after elevation
cd /d "%~dp0"

REM Check if Python 3.7+ is installed
set "PYTHON_EXE=python"
python -c "import sys; sys.exit(0 if sys.version_info >= (3,7) else 1)" >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Python 3.7+ is not installed or not the default.
    IF NOT EXIST "python_installer.exe" (
        echo [INFO] Downloading Python 3.10.11 - this may take a moment...
        curl -# -L -o python_installer.exe https://www.python.org/ftp/python/3.10.11/python-3.10.11-amd64.exe
    ) ELSE (
        echo [INFO] Local Python installer found, skipping download...
    )
    echo [INFO] Installing Python 3.10 - this may take a minute...
    start /wait python_installer.exe /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
    echo [INFO] Python 3.10 installed successfully.
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
)

echo [1/3] Creating Python Virtual Environment...
IF NOT EXIST "venv" (
    "%PYTHON_EXE%" -m venv venv
) ELSE (
    echo venv already exists.
)

echo [2/3] Installing Python Dependencies...
call venv\Scripts\activate
pip install -r requirements.txt

echo [3/4] Configuring Client Credentials...
python setup_credentials.py

echo.
echo [4/4] Downloading External Dependencies (MediaMTX, FFmpeg)...
python setup.py

echo.
echo ===================================================
echo Base Setup Complete!
echo Configuring 24/7 background mode (startup)...
echo ===================================================
call install_startup.bat

echo.
echo ===================================================
echo Configuring Windows Firewall...
echo ===================================================
set "FW_PORTS=8080,8554"
IF EXIST "firewall_ports.txt" (
    set /p FW_PORTS=<firewall_ports.txt
    del firewall_ports.txt
)
netsh advfirewall firewall add rule name="NVR Agent Ports" dir=in action=allow protocol=TCP localport=%FW_PORTS% >nul
echo [SUCCESS] Firewall ports %FW_PORTS% opened!

echo.
echo ===================================================
echo Starting the PC Screen-to-NVR Agent Silently...
echo ===================================================
wscript.exe "run_silent.vbs"
