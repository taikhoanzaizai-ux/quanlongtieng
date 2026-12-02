@echo off
setlocal
cd /d "%~dp0"
title Cai AI kich ban - Ollama
where ollama >nul 2>nul
if errorlevel 1 (
  echo Chua tim thay Ollama. Cai tu https://ollama.com/download/windows
  start "" "https://ollama.com/download/windows"
  echo Sau khi cai, mo lai CAI_AI_KICH_BAN.bat.
  pause
  exit /b 1
)
echo Chon model can tai:
echo 1. Qwen2.5 7B - mac dinh
echo 2. Qwen2.5 3B - nhe hon
echo 3. Llama 3.1 8B
echo 4. Gemma 3 4B
choice /c 1234 /n /m "Chon model 1-4: "
set "MODEL_CHOICE=%errorlevel%"
set "REVOICE_MODEL="
if "%MODEL_CHOICE%"=="1" set "REVOICE_MODEL=qwen2.5:7b"
if "%MODEL_CHOICE%"=="2" set "REVOICE_MODEL=qwen2.5:3b"
if "%MODEL_CHOICE%"=="3" set "REVOICE_MODEL=llama3.1:8b"
if "%MODEL_CHOICE%"=="4" set "REVOICE_MODEL=gemma3:4b"
if not defined REVOICE_MODEL (
 echo Lua chon khong hop le.
 pause
 exit /b 1
)
set "OLLAMA_HOST=127.0.0.1:11435"
set "OLLAMA_MODELS=%~dp0models\ollama"
echo Model Ollama cua tool: %OLLAMA_MODELS%
start "" /b ollama serve
powershell -NoProfile -Command "for ($i=0; $i -lt 30; $i++) {try {$null=Invoke-WebRequest -UseBasicParsing http://127.0.0.1:11435 -TimeoutSec 1; exit 0} catch {}; Start-Sleep -Seconds 1}; exit 1"
if errorlevel 1 (
 echo Chua ket noi duoc Ollama. Mo ung dung Ollama roi thu lai.
 pause
 exit /b 1
)
echo Dang tai %REVOICE_MODEL%. Lan dau co the can nhieu GB dung luong.
ollama pull %REVOICE_MODEL%
if errorlevel 1 (
 echo Tai model that bai. Kiem tra Internet va dung luong.
 pause
 exit /b 1
)
echo Da san sang. Mo Quân Auto Lồng Tiếng.cmd, chon Ollama va dung model %REVOICE_MODEL%.
echo Neu dung OpenAI, Gemini hoac DeepSeek API thi khong can Ollama.
pause
