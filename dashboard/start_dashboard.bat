@echo off
REM Kalshi live dashboard - read-only, public data. Leave this window open while you use the page.
cd /d "%~dp0\.."
set PY=python
where py >nul 2>nul && set PY=py
echo Checking Python packages (first run takes a minute)...
%PY% -m pip install -q -r requirements.txt
start "" cmd /c "timeout /t 5 >nul & start http://localhost:8090"
%PY% dashboard\live.py --ipad
pause
