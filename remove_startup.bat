@echo off
echo ===================================================
echo Removing PC Screen-to-NVR Agent from Windows Startup
echo ===================================================

set "STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "SHORTCUT=%STARTUP_FOLDER%\PCScreenToNVR.lnk"

if exist "%SHORTCUT%" (
    del "%SHORTCUT%"
    echo [SUCCESS] Removed from Windows Startup.
) else (
    echo [INFO] Startup shortcut not found.
)

pause
