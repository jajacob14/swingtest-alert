@echo off
REM Kalshi live dashboard - read-only, public data. Leave this window open while you use the page.
cd /d "%~dp0\.."
if not exist "dashboard\live.py" (
  echo.
  echo This was opened from inside the ZIP. Close this window, right-click swingtest-alert-main.zip,
  echo choose "Extract All...", then open the extracted dashboard folder and double-click start_dashboard again.
  echo.
  pause
  exit /b
)
REM close an older dashboard that is still running (it would keep showing the old page)
for /f "tokens=5" %%p in ('netstat -ano ^| findstr /r /c:":8090 .*LISTENING"') do (
  echo Closing an older dashboard that was still running...
  taskkill /PID %%p /F >nul 2>&1
)
set PY=python
where py >nul 2>nul && set PY=py
echo Checking Python packages (first run takes a minute)...
%PY% -m pip install -q --disable-pip-version-check --no-warn-script-location numpy pandas requests websocket-client tzdata
if errorlevel 1 echo Package install failed - send a screenshot of this window.
start "" cmd /c "timeout /t 5 >nul & start http://localhost:8090"
%PY% dashboard\live.py --ipad
pause
