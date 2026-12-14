@echo off
REM Downloads the latest version from GitHub into this folder (your saved ntfy topics and call log are kept), then starts it.
REM It runs from a temporary copy, because the update replaces this file too.
if not "%~1"=="--run" (
  copy /y "%~f0" "%TEMP%\swingtest_update.bat" >nul
  "%TEMP%\swingtest_update.bat" --run "%~dp0"
  exit /b
)
cd /d "%~2\.."
if not exist "dashboard\live.py" (
  echo Extract the ZIP first ^(right-click it, Extract All^), then run update_dashboard from the extracted dashboard folder.
  pause
  exit /b
)
echo Downloading the latest dashboard from GitHub...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; [Net.ServicePointManager]::SecurityProtocol='Tls12'; $z=Join-Path $env:TEMP 'swingtest-latest.zip'; $d=Join-Path $env:TEMP 'swingtest-latest'; Invoke-WebRequest 'https://github.com/jajacob14/swingtest-alert/archive/refs/heads/main.zip' -OutFile $z -UseBasicParsing; if (Test-Path $d) { Remove-Item $d -Recurse -Force }; Expand-Archive $z $d -Force; Copy-Item (Join-Path $d 'swingtest-alert-main\*') -Destination (Get-Location) -Recurse -Force; Write-Host 'Updated to the latest version.'"
if errorlevel 1 (
  echo Update failed - send a screenshot of this window.
  pause
  exit /b 1
)
call "dashboard\start_dashboard.bat"
