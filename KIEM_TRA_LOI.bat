@echo off
chcp 65001 >nul
cd /d "%~dp0"
call "Quân Auto Lồng Tiếng.cmd" --diagnose
if exist "logs\khoi_dong.log" start "" notepad.exe "logs\khoi_dong.log"
pause
