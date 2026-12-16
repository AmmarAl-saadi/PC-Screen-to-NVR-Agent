@echo off
echo ===================================================
echo Setting up PC Screen-to-NVR Agent for 24/7 Startup
echo ===================================================

set "SCRIPT_DIR=%~dp0"
set "VBS_FILE=%SCRIPT_DIR%run_silent.vbs"
set "STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "SHORTCUT=%STARTUP_FOLDER%\PCScreenToNVR.lnk"

:: Create run_silent.vbs script
echo Set WshShell = CreateObject("WScript.Shell") > "%VBS_FILE%"
echo WshShell.CurrentDirectory = "%SCRIPT_DIR:~0,-1%" >> "%VBS_FILE%"
echo WshShell.Run """%SCRIPT_DIR%run.bat""", 0 >> "%VBS_FILE%"
echo Set WshShell = Nothing >> "%VBS_FILE%"

:: Create shortcut in Windows Startup folder via VBScript to avoid powershell parsing errors
set "MAKESHC=%SCRIPT_DIR%makeshc.vbs"
echo Set WshShell = CreateObject("WScript.Shell") > "%MAKESHC%"
echo Set oShellLink = WshShell.CreateShortcut("%SHORTCUT%") >> "%MAKESHC%"
echo oShellLink.TargetPath = "wscript.exe" >> "%MAKESHC%"
echo oShellLink.Arguments = """%VBS_FILE%""" >> "%MAKESHC%"
echo oShellLink.Save >> "%MAKESHC%"
cscript //nologo "%MAKESHC%"
del "%MAKESHC%"

echo.
echo [SUCCESS] Agent is now registered to start automatically in the background whenever Windows starts!
echo.
