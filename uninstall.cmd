@echo off
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0installer\setup.ps1" -Uninstall %*
set "result=%errorlevel%"
pause
exit /b %result%

