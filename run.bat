@echo off
echo Starting PC Screen-to-NVR Agent...

REM Clean up any background zombie processes from previous runs
taskkill /F /IM mediamtx.exe /T 2>nul
taskkill /F /IM ffmpeg.exe /T 2>nul
taskkill /F /IM python.exe /T 2>nul

call venv\Scripts\activate

REM Start the Status Dashboard in the background
start /B python status_server.py

REM Start the main Orchestrator
python agent.py
