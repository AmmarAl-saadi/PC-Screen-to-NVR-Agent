Set WshShell = CreateObject("WScript.Shell") 
WshShell.CurrentDirectory = "C:\Users\user\Documents\MY WEBSITES\PC Screen-to-NVR Streaming & Recording Agent" 
WshShell.Run """C:\Users\user\Documents\MY WEBSITES\PC Screen-to-NVR Streaming & Recording Agent\run.bat""", 0 
Set WshShell = Nothing 
