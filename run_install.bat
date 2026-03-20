@echo off
echo Running Miniconda installer...
powershell -ExecutionPolicy Bypass -File "%~dp0install_miniconda.ps1"
echo.
echo Done! Please close this window and open a NEW Command Prompt.
pause
