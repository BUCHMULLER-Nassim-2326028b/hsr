@echo off
cd /d "%~dp0"
python "%~dp0src\serveur.py" --desktop
if errorlevel 1 pause
