@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Quan Auto Long Tieng
set "TEMP=%~dp0runtime\tmp"
set "TMP=%~dp0runtime\tmp"
set "TMPDIR=%~dp0runtime\tmp"
set "PYTHONPYCACHEPREFIX=%~dp0runtime\pycache"
set "PIP_CACHE_DIR=%~dp0runtime\cache\pip"
if not exist "%TEMP%" mkdir "%TEMP%"
if not exist "%TEMP%" goto notwritable
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
if not exist "engine\bootstrap.py" goto missingfiles
where py >nul 2>nul
if errorlevel 1 goto try_python
py -3.11 -c "import struct;raise SystemExit(struct.calcsize('P')!=8)" >nul 2>nul
if errorlevel 1 goto try_py312
py -3.11 -u engine\bootstrap.py %*
set "REVOICE_EXIT=%errorlevel%"
goto finished
:try_py312
py -3.12 -c "import struct;raise SystemExit(struct.calcsize('P')!=8)" >nul 2>nul
if errorlevel 1 goto try_python
py -3.12 -u engine\bootstrap.py %*
set "REVOICE_EXIT=%errorlevel%"
goto finished
:try_python
where python >nul 2>nul
if errorlevel 1 goto try_venv
python -c "import sys;raise SystemExit(sys.version_info[:2] not in ((3,11),(3,12)))" >nul 2>nul
if errorlevel 1 goto try_venv
python -u engine\bootstrap.py %*
set "REVOICE_EXIT=%errorlevel%"
goto finished
:try_venv
if not exist ".venv\Scripts\python.exe" goto missingpython
".venv\Scripts\python.exe" -u engine\bootstrap.py %*
set "REVOICE_EXIT=%errorlevel%"
goto finished
:notwritable
echo Khong ghi duoc vao thu muc dang giai nen. Hay chuyen ca thu muc sang vi tri co quyen ghi.
pause
exit /b 1
:missingpython
echo Khong tim thay Python phu hop.
echo Cai Python 3.11 x64, bat Add Python to PATH va Python Launcher.
echo Sau do mo lai Quân Auto Lồng Tiếng.cmd. Khong can xoa thu muc data hoac models.
pause
exit /b 1
:missingfiles
echo Thieu engine\bootstrap.py. Hay giai nen toan bo goi moi vao cung mot thu muc.
echo Khong chay file BAT truc tiep ben trong file ZIP.
pause
exit /b 1
:finished
if "%REVOICE_EXIT%"=="0" exit /b 0
echo.
echo Xem loi o tren hoac gui file logs\khoi_dong.log.
echo Khong co cua so PowerShell cho trinh duyet nao can doi.
pause
exit /b %REVOICE_EXIT%
