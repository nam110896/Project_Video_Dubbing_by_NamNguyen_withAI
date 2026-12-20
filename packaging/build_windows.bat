@echo off
setlocal
cd /d "%~dp0.."
echo Developer rebuild only. To use the app, open dist\VietnameseSubtitleAIDubberPro_Setup.exe instead.
echo This rebuild uses internet access for build dependencies.
powershell.exe -NoProfile -File "%~dp0rebuild.ps1"
if errorlevel 1 (
  echo Could not finish the build. See the preceding message.
  pause
  exit /b 1
)
start "" explorer.exe "%CD%\dist"
