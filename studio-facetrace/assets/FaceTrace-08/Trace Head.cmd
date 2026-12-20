@echo off
setlocal
set "TEMP=%~dp0temp"
set "TMP=%TEMP%"
if not exist "%TEMP%" mkdir "%TEMP%"
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0run.ps1" "%~1"
if errorlevel 1 (
 echo Trace failed. See the message above.
 pause
 exit /b 1
)
if "%~1"=="" pause
