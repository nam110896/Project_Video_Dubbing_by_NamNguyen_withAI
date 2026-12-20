Unicode true
SetCompressor zlib
Name "Vietnamese Subtitle AI Dubber Pro 2.2.13"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.13.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.13"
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
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber trước khi cập nhật lên 2.2.13." IDOK proceed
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
  StrCmp $0 "2.2.9" supported
  StrCmp $0 "2.2.10" supported
  StrCmp $0 "2.2.11" supported
  StrCmp $0 "2.2.12" supported
  StrCmp $0 "2.2.13" supported
  MessageBox MB_OK "Cần bản 2.2.6, 2.2.7, 2.2.8, 2.2.9, 2.2.10, 2.2.11 hoặc 2.2.12."
  Abort
  supported:
  ClearErrors
  SetOverwrite on
  CreateDirectory "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  CreateDirectory "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  CreateDirectory "$INSTDIR\backup_before_2.2.13\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\main_window.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\main_window.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\main_window.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\main_window.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\subtitle_editor_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\subtitle_editor_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\subtitle_editor_tab.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\subtitle_editor_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\gpt_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\gpt_dialog.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\gpt_dialog.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\ai_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\ai_manager.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\ai_manager.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\ai_manager.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\export_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\export_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\export_tab.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\export_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\options22.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\options22.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\options22.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\options22.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\studio21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\studio21.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\studio21.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\studio21.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\workspace.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\workspace.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\workspace.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\workspace.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\translate_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\translate_dialog.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\translate_dialog.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\translate_dialog.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\audio_mixer.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\audio_mixer.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\audio_mixer.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\audio_mixer.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\deep.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\deep.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\deep.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\deep.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\export_names.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\export_names.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\export_names.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\export_names.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\local_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\local_review.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\local_review.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\local_review.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\narration.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\narration.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\narration.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\narration.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\edge_pool.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\tts\edge_pool.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\edge_pool.py" "$INSTDIR\backup_before_2.2.13\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\tts\edge_pool.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\voice_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\tts\voice_manager.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\voice_manager.py" "$INSTDIR\backup_before_2.2.13\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\tts\voice_manager.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\widgets.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\widgets.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\widgets.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\widgets.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\chat_txt.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\chat_txt.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\chat_txt.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\chat_txt.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\merger.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\merger.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\merger.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\merger.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\lab_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\lab_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\lab_tab.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\lab_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\tools229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\tools229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\tools229.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\tools229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\drive229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\drive229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\drive229.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\drive229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\local229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\local229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\local229.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\local229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\trim229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\trim229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\trim229.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\trim229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\finishing.py" 0 failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\finishing.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\finishing.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\finishing.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\auto_timing.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\auto_timing.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\auto_timing.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\auto_timing.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\audio_sync.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\audio_sync.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\audio_sync.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\audio_sync.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\media21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\media21.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\media21.py" "$INSTDIR\backup_before_2.2.13\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\core\media21.py" 0 failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  File "..\core\media21.py"
  IfErrors failed
  File "..\core\audio_sync.py"
  IfErrors failed
  File "..\core\auto_timing.py"
  IfErrors failed
  File "..\core\smart_cleanup.py"
  IfErrors failed
  File "..\core\finishing.py"
  IfErrors failed
  File "..\core\audio_mixer.py"
  IfErrors failed
  File "..\core\deep.py"
  IfErrors failed
  File "..\core\export_names.py"
  IfErrors failed
  File "..\core\local_review.py"
  IfErrors failed
  File "..\core\narration.py"
  IfErrors failed
  File "..\core\drive229.py"
  IfErrors failed
  File "..\core\local229.py"
  IfErrors failed
  File "..\core\trim229.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\tts\tts_cache.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\tts\tts_cache.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\tts_cache.py" "$INSTDIR\backup_before_2.2.13\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\tts\tts_cache.py" 0 failed
  SetOutPath "$INSTDIR\_internal\tts"
  IfErrors failed
  File "..\tts\tts_cache.py"
  IfErrors failed
  File "..\tts\edge_pool.py"
  IfErrors failed
  File "..\tts\voice_manager.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\resume13.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\resume13.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\resume13.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\resume13.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\voice_studio_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\voice_studio_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\voice_studio_tab.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\voice_studio_tab.py" 0 failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  File "..\app\voice_studio_tab.py"
  IfErrors failed
  File "..\app\resume13.py"
  IfErrors failed
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  File "..\app\gpt_dialog.py"
  IfErrors failed
  File "..\app\ai_manager.py"
  IfErrors failed
  File "..\app\export_tab.py"
  IfErrors failed
  File "..\app\options22.py"
  IfErrors failed
  File "..\app\studio21.py"
  IfErrors failed
  File "..\app\workspace.py"
  IfErrors failed
  File "..\app\translate_dialog.py"
  IfErrors failed
  File "..\app\widgets.py"
  IfErrors failed
  File "..\app\chat_txt.py"
  IfErrors failed
  File "..\app\merger.py"
  IfErrors failed
  File "..\app\lab_tab.py"
  IfErrors failed
  File "..\app\tools229.py"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\review_dialog.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\review_dialog.py" "$INSTDIR\backup_before_2.2.13\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.13\app\review_dialog.py" 0 failed
  File "..\app\review_dialog.py"
  IfErrors failed
  File "..\app\main_window.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.13"
  IfErrors failed
  MessageBox MB_OK "Đã cập nhật 2.2.13. Mở lại phim và chọn Biên tập → Tiếp tục tạo giọng."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật đầy đủ. Đóng ứng dụng rồi chạy lại. Bản sao mã cũ ở backup_before_2.2.13."
    Abort
  done:
SectionEnd
