@echo off
cd /d "%~dp0"
python "%~dp0src\server.py"
if errorlevel 1 pause
