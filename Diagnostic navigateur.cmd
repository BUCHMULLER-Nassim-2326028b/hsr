@echo off
cd /d "%~dp0"
python "%~dp0src\serveur.py"
if errorlevel 1 pause
