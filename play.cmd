@echo off
setlocal
pushd "%~dp0src" || exit /b 1
python -m happystudio play
set "exit_code=%errorlevel%"
popd
if not "%exit_code%"=="0" pause
exit /b %exit_code%
