Unicode true
Name "Vietnamese Subtitle AI Dubber Pro 2.1.0"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.1.0.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.1.0"
Page instfiles
Function .onInit
  IfFileExists "$INSTDIR\VietnameseSubtitleAIDubberPro.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\import_video_tab.py" 0 missing
  IfFileExists "$INSTDIR\_internal\core\ocr_engine.py" 0 missing
  IfFileExists "$INSTDIR\_internal\bin\ffmpeg.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\defaults.py" 0 missing
  IfFileExists "$INSTDIR\_internal\models\chi_sim.traineddata" 0 missing
  MessageBox MB_OKCANCEL "Lưu dự án và đóng Video Dubber 2.0.13 trước khi cập nhật lên 2.1.0." IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Hãy dùng Full Setup 2.1.0 để cài đủ thành phần."
    Abort
  proceed:
FunctionEnd
Section
  SetOverwrite on
  ClearErrors
  SetOutPath "$INSTDIR\_internal\core"
  File "..\core\*.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\tts"
  File "..\tts\*.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\config"
  File "..\config\*.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  File "..\app\*.py"
  IfErrors failed
  File "..\app\*.txt"
  File "..\app\*.md"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.1.0"
  MessageBox MB_OK "Đã cập nhật 2.1.0. Mở ứng dụng và chọn Dự án để tiếp tục."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
