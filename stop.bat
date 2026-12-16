@echo off
echo ===================================================
echo Terminating PC Screen-to-NVR Agent processes...
echo ===================================================

echo Stopping Python scripts...
taskkill /F /IM python.exe /T >nul 2>&1
taskkill /F /IM pythonw.exe /T >nul 2>&1

echo Stopping MediaMTX...
taskkill /F /IM mediamtx.exe /T >nul 2>&1

echo Stopping FFmpeg...
taskkill /F /IM ffmpeg.exe /T >nul 2>&1

echo.
echo ===================================================
echo [SUCCESS] All agent processes have been terminated!
echo ===================================================
pause
