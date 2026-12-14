@echo off
cd /d "%~dp0"
python "%~dp0src\server.py" --desktop
if errorlevel 1 pause
