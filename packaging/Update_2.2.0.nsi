Unicode true
Name "Vietnamese Subtitle AI Dubber Pro 2.2.0"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.0.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.0"
Page instfiles
Function .onInit
  IfFileExists "$INSTDIR\VietnameseSubtitleAIDubberPro.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\import_video_tab.py" 0 missing
  IfFileExists "$INSTDIR\_internal\core\ocr_engine.py" 0 missing
  IfFileExists "$INSTDIR\_internal\bin\ffmpeg.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\workspace.py" 0 missing
  IfFileExists "$INSTDIR\_internal\models\chi_sim.traineddata" 0 missing
  MessageBox MB_OKCANCEL "Lưu dự án và đóng Video Dubber 2.1.0 trước khi cập nhật lên 2.2.0." IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Hãy dùng Full Setup 2.2.0 để cài đủ thành phần."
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
  SetOutPath "$INSTDIR\_internal"
  File /r /x __pycache__ "..\win_voice\*"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\models\nano"
  File /r /x __pycache__ "..\models\nano\*"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\vieneu"
  File /r /x __pycache__ "..\vieneu\*"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\vieneu_utils"
  File /r /x __pycache__ "..\vieneu_utils\*"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\notices\VieNeu"
  File /r /x __pycache__ "..\notices\VieNeu\*"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.0"
  MessageBox MB_OK "Đã cập nhật 2.2.0. Mở ứng dụng và chọn Dự án để tiếp tục."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
