Unicode true
Name "Vietnamese Subtitle AI Dubber Pro 2.2.2"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.2.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.2"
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
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber trước khi cập nhật lên 2.2.2." IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Hãy cài Full Setup 2.2.0 trước."
    Abort
  proceed:
FunctionEnd
Section
  ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion"
  StrCmp $0 "2.2.0" supported
  StrCmp $0 "2.2.1" supported
  StrCmp $0 "2.2.2" supported
  StrCmp $0 "" supported
  MessageBox MB_OK "Chỉ áp dụng cho phiên bản 2.2.0, 2.2.1 hoặc 2.2.2."
  Abort
  supported:
  ClearErrors
  SetOverwrite on
  CreateDirectory "$INSTDIR\backup_before_2.2.2"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  CreateDirectory "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$OUTDIR\export_names.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\export_names.py" +4 0
  CopyFiles /SILENT "$OUTDIR\export_names.py" "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\export_names.py" 0 failed
  File "..\core\export_names.py"
  IfErrors failed
  IfFileExists "$OUTDIR\google_modes.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\google_modes.py" +4 0
  CopyFiles /SILENT "$OUTDIR\google_modes.py" "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\google_modes.py" 0 failed
  File "..\core\google_modes.py"
  IfErrors failed
  IfFileExists "$OUTDIR\lab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\lab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\lab.py" "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\lab.py" 0 failed
  File "..\core\lab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\video_exporter.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\video_exporter.py" +4 0
  CopyFiles /SILENT "$OUTDIR\video_exporter.py" "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\video_exporter.py" 0 failed
  File "..\core\video_exporter.py"
  IfErrors failed
  IfFileExists "$OUTDIR\media21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\media21.py" +4 0
  CopyFiles /SILENT "$OUTDIR\media21.py" "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\media21.py" 0 failed
  File "..\core\media21.py"
  IfErrors failed
  IfFileExists "$OUTDIR\deep.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\deep.py" +4 0
  CopyFiles /SILENT "$OUTDIR\deep.py" "$INSTDIR\backup_before_2.2.2\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\core\deep.py" 0 failed
  File "..\core\deep.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  CreateDirectory "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$OUTDIR\main_window.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\main_window.py" +4 0
  CopyFiles /SILENT "$OUTDIR\main_window.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\main_window.py" 0 failed
  File "..\app\main_window.py"
  IfErrors failed
  IfFileExists "$OUTDIR\gpt_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\gpt_dialog.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\gpt_dialog.py" 0 failed
  File "..\app\gpt_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\lab_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\lab_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\lab_tab.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\lab_tab.py" 0 failed
  File "..\app\lab_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\translate_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\translate_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\translate_dialog.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\translate_dialog.py" 0 failed
  File "..\app\translate_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_editor_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\subtitle_editor_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_editor_tab.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\subtitle_editor_tab.py" 0 failed
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\chat_txt.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\chat_txt.py" +4 0
  CopyFiles /SILENT "$OUTDIR\chat_txt.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\chat_txt.py" 0 failed
  File "..\app\chat_txt.py"
  IfErrors failed
  IfFileExists "$OUTDIR\export_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\export_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\export_tab.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\export_tab.py" 0 failed
  File "..\app\export_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\studio21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\studio21.py" +4 0
  CopyFiles /SILENT "$OUTDIR\studio21.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\studio21.py" 0 failed
  File "..\app\studio21.py"
  IfErrors failed
  IfFileExists "$OUTDIR\workspace.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\workspace.py" +4 0
  CopyFiles /SILENT "$OUTDIR\workspace.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\workspace.py" 0 failed
  File "..\app\workspace.py"
  IfErrors failed
  IfFileExists "$OUTDIR\merger.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\merger.py" +4 0
  CopyFiles /SILENT "$OUTDIR\merger.py" "$INSTDIR\backup_before_2.2.2\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.2\app\merger.py" 0 failed
  File "..\app\merger.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.2"
  MessageBox MB_OK "Đã cập nhật 2.2.2. Mở ứng dụng và xuất phim theo tên mới để tiếp tục."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
