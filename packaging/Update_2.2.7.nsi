Unicode true
SetCompressor zlib
Name "Vietnamese Subtitle AI Dubber Pro 2.2.7"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.7.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.7"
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
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber trước khi cập nhật lên 2.2.7." IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Hãy cài bản 2.2.6 trước."
    Abort
  proceed:
FunctionEnd
Section
  ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion"
  StrCmp $0 "2.2.6" supported
  StrCmp $0 "2.2.7" supported
  MessageBox MB_OK "Chỉ cập nhật từ bản 2.2.6."
  Abort
  supported:
  ClearErrors
  SetOverwrite on
  SetOutPath "$INSTDIR\_internal\app"
  CreateDirectory "$INSTDIR\backup_before_2.2.7\app"
  IfErrors failed
  IfFileExists "$OUTDIR\main_window.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.7\app\main_window.py" +4 0
  CopyFiles /SILENT "$OUTDIR\main_window.py" "$INSTDIR\backup_before_2.2.7\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.7\app\main_window.py" 0 failed
  File "..\app\main_window.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_editor_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.7\app\subtitle_editor_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_editor_tab.py" "$INSTDIR\backup_before_2.2.7\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.7\app\subtitle_editor_tab.py" 0 failed
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\gpt_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.7\app\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\gpt_dialog.py" "$INSTDIR\backup_before_2.2.7\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.7\app\gpt_dialog.py" 0 failed
  File "..\app\gpt_dialog.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.7"
  MessageBox MB_OK "Đã cập nhật 2.2.7. Vào Biên tập và chọn Tạo thẳng MP4."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
