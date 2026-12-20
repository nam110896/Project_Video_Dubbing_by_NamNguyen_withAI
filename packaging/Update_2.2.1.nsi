Unicode true
Name "Vietnamese Subtitle AI Dubber Pro 2.2.1"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.1.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.1"
Page instfiles
Function .onInit
  IfFileExists "$INSTDIR\VietnameseSubtitleAIDubberPro.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\import_video_tab.py" 0 missing
  IfFileExists "$INSTDIR\_internal\core\ocr_engine.py" 0 missing
  IfFileExists "$INSTDIR\_internal\bin\ffmpeg.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\workspace.py" 0 missing
  IfFileExists "$INSTDIR\_internal\models\chi_sim.traineddata" 0 missing
  IfFileExists "$INSTDIR\_internal\app\options22.py" 0 missing
  IfFileExists "$INSTDIR\_internal\core\lab.py" 0 missing
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber 2.2.0. Cập nhật lên 2.2.1 để thêm Google Web và so sánh Google Cloud?" IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Không tìm thấy bản 2.2.0. Hãy cài Full Setup 2.2.0 trước."
    Abort
  proceed:
FunctionEnd
Section
  ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion"
  StrCmp $0 "2.2.0" supported
  StrCmp $0 "2.2.1" supported
  StrCmp $0 "" supported
  MessageBox MB_OK "Chỉ áp dụng cho phiên bản 2.2.0 hoặc 2.2.1."
  Abort
  supported:
  SetOverwrite on
  ClearErrors
  CreateDirectory "$INSTDIR\backup_2.2.0"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  File "..\core\google_modes.py"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\lab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\lab.py" "$INSTDIR\backup_2.2.0"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\lab.py" 0 failed
  File "..\core\lab.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfFileExists "$INSTDIR\backup_2.2.0\lab_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\lab_tab.py" "$INSTDIR\backup_2.2.0"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\lab_tab.py" 0 failed
  File "..\app\lab_tab.py"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\translate_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\translate_dialog.py" "$INSTDIR\backup_2.2.0"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\translate_dialog.py" 0 failed
  File "..\app\translate_dialog.py"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\main_window.py" +4 0
  CopyFiles /SILENT "$OUTDIR\main_window.py" "$INSTDIR\backup_2.2.0"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\main_window.py" 0 failed
  File "..\app\main_window.py"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\gpt_dialog.py" "$INSTDIR\backup_2.2.0"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_2.2.0\gpt_dialog.py" 0 failed
  File "..\app\gpt_dialog.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.1"
  MessageBox MB_OK "Đã cập nhật 2.2.1. Mở ứng dụng và chọn AI Translation Lab để tiếp tục."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
