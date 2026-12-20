Unicode true
SetCompressor zlib
Name "Vietnamese Subtitle AI Dubber Pro 2.2.8"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.8.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.8"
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
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber trước khi cập nhật lên 2.2.8." IDOK proceed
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
  StrCmp $0 "2.2.8" supported
  MessageBox MB_OK "Cần bản 2.2.6 hoặc 2.2.7."
  Abort
  supported:
  ClearErrors
  SetOverwrite on
  SetOutPath "$INSTDIR\_internal\app"
  CreateDirectory "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$OUTDIR\main_window.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\main_window.py" +4 0
  CopyFiles /SILENT "$OUTDIR\main_window.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\main_window.py" 0 failed
  File "..\app\main_window.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_editor_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\subtitle_editor_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_editor_tab.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\subtitle_editor_tab.py" 0 failed
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\gpt_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\gpt_dialog.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\gpt_dialog.py" 0 failed
  File "..\app\gpt_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\ai_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\ai_manager.py" +4 0
  CopyFiles /SILENT "$OUTDIR\ai_manager.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\ai_manager.py" 0 failed
  File "..\app\ai_manager.py"
  IfErrors failed
  IfFileExists "$OUTDIR\export_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\export_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\export_tab.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\export_tab.py" 0 failed
  File "..\app\export_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\options22.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\options22.py" +4 0
  CopyFiles /SILENT "$OUTDIR\options22.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\options22.py" 0 failed
  File "..\app\options22.py"
  IfErrors failed
  IfFileExists "$OUTDIR\studio21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\studio21.py" +4 0
  CopyFiles /SILENT "$OUTDIR\studio21.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\studio21.py" 0 failed
  File "..\app\studio21.py"
  IfErrors failed
  IfFileExists "$OUTDIR\workspace.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\workspace.py" +4 0
  CopyFiles /SILENT "$OUTDIR\workspace.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\workspace.py" 0 failed
  File "..\app\workspace.py"
  IfErrors failed
  IfFileExists "$OUTDIR\translate_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\translate_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\translate_dialog.py" "$INSTDIR\backup_before_2.2.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\app\translate_dialog.py" 0 failed
  File "..\app\translate_dialog.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  CreateDirectory "$INSTDIR\backup_before_2.2.8\core"
  IfErrors failed
  IfFileExists "$OUTDIR\audio_mixer.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\audio_mixer.py" +4 0
  CopyFiles /SILENT "$OUTDIR\audio_mixer.py" "$INSTDIR\backup_before_2.2.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\audio_mixer.py" 0 failed
  File "..\core\audio_mixer.py"
  IfErrors failed
  IfFileExists "$OUTDIR\deep.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\deep.py" +4 0
  CopyFiles /SILENT "$OUTDIR\deep.py" "$INSTDIR\backup_before_2.2.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\deep.py" 0 failed
  File "..\core\deep.py"
  IfErrors failed
  IfFileExists "$OUTDIR\export_names.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\export_names.py" +4 0
  CopyFiles /SILENT "$OUTDIR\export_names.py" "$INSTDIR\backup_before_2.2.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\export_names.py" 0 failed
  File "..\core\export_names.py"
  IfErrors failed
  IfFileExists "$OUTDIR\local_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\local_review.py" +4 0
  CopyFiles /SILENT "$OUTDIR\local_review.py" "$INSTDIR\backup_before_2.2.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\local_review.py" 0 failed
  File "..\core\local_review.py"
  IfErrors failed
  IfFileExists "$OUTDIR\narration.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\narration.py" +4 0
  CopyFiles /SILENT "$OUTDIR\narration.py" "$INSTDIR\backup_before_2.2.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\core\narration.py" 0 failed
  File "..\core\narration.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\tts"
  CreateDirectory "$INSTDIR\backup_before_2.2.8\tts"
  IfErrors failed
  IfFileExists "$OUTDIR\edge_pool.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\tts\edge_pool.py" +4 0
  CopyFiles /SILENT "$OUTDIR\edge_pool.py" "$INSTDIR\backup_before_2.2.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\tts\edge_pool.py" 0 failed
  File "..\tts\edge_pool.py"
  IfErrors failed
  IfFileExists "$OUTDIR\voice_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.8\tts\voice_manager.py" +4 0
  CopyFiles /SILENT "$OUTDIR\voice_manager.py" "$INSTDIR\backup_before_2.2.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.8\tts\voice_manager.py" 0 failed
  File "..\tts\voice_manager.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.8"
  MessageBox MB_OK "Đã cập nhật 2.2.8. Tạo giọng AI để lưu MP3. Trong tab Xuất, chọn bản đọc cho phim."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
