Unicode true
SetCompressor zlib
Name "Vietnamese Subtitle AI Dubber Pro 3.1.8"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_3.1.8.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 3.1.8"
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
  IfFileExists "$INSTDIR\_internal\_sqlite3.pyd" 0 nosql
  IfFileExists "$INSTDIR\_internal\sqlite3.dll" 0 nosql
  Goto sqlok
  nosql:
    MessageBox MB_OK "Thiếu SQLite. Cài Full Setup 2.2.32 hoặc mới hơn trước."
    Abort
  sqlok:
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber trước khi cập nhật lên 3.1.8." IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Không tìm thấy đủ tệp ứng dụng trong $INSTDIR. Hãy kiểm tra thư mục cài đặt."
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
  StrCmp $0 "2.2.14" supported
  StrCmp $0 "2.2.15" supported
  StrCmp $0 "2.2.16" supported
  StrCmp $0 "2.2.17" supported
  StrCmp $0 "2.2.18" supported
  StrCmp $0 "2.2.19" supported
  StrCmp $0 "2.2.20" supported
  StrCmp $0 "2.2.21" supported
  StrCmp $0 "2.2.22" supported
  StrCmp $0 "2.2.23" supported
  StrCmp $0 "2.2.24" supported
  StrCmp $0 "2.2.25" supported
  StrCmp $0 "2.2.26" supported
  StrCmp $0 "2.2.27" supported
  StrCmp $0 "2.2.28" supported
  StrCmp $0 "2.2.29" supported
  StrCmp $0 "2.2.30" supported
  StrCmp $0 "2.2.31" supported
  StrCmp $0 "2.2.32" supported
  StrCmp $0 "2.2.33" supported
  StrCmp $0 "2.2.34" supported
  StrCmp $0 "2.2.35" supported
  StrCmp $0 "3.0.0" supported
  StrCmp $0 "3.0.1" supported
  StrCmp $0 "3.0.2" supported
  StrCmp $0 "3.0.3" supported
  StrCmp $0 "3.0.4" supported
  StrCmp $0 "3.0.5" supported
  StrCmp $0 "3.1.0" supported
  StrCmp $0 "3.1.1" supported
  StrCmp $0 "3.1.2" supported
  StrCmp $0 "3.1.3" supported
  StrCmp $0 "3.1.4" supported
  StrCmp $0 "3.1.5" supported
  StrCmp $0 "3.1.6" supported
  StrCmp $0 "3.1.7" supported
  StrCmp $0 "3.1.8" supported
  MessageBox MB_OK "Cần cài Video Dubber Pro từ 2.2.6 đến 3.1.8 trước."
  Abort
  supported:
  ClearErrors
  SetOverwrite on
  CreateDirectory "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  CreateDirectory "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  CreateDirectory "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\main_window.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\main_window.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\main_window.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\main_window.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\subtitle_editor_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\subtitle_editor_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\subtitle_editor_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\subtitle_editor_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\gpt_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\gpt_dialog.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\gpt_dialog.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\ai_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\ai_manager.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\ai_manager.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\ai_manager.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\export_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\export_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\export_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\export_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\options22.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\options22.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\options22.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\options22.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\studio21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\studio21.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\studio21.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\studio21.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\workspace.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\workspace.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\workspace.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\workspace.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\translate_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\translate_dialog.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\translate_dialog.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\translate_dialog.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\audio_mixer.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\audio_mixer.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\audio_mixer.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\audio_mixer.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\deep.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\deep.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\deep.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\deep.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\export_names.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\export_names.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\export_names.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\export_names.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\local_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\local_review.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\local_review.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\local_review.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\narration.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\narration.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\narration.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\narration.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\edge_pool.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\edge_pool.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\edge_pool.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\edge_pool.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\voice_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\voice_manager.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\voice_manager.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\voice_manager.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\widgets.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\widgets.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\widgets.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\widgets.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\chat_txt.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\chat_txt.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\chat_txt.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\chat_txt.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\merger.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\merger.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\merger.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\merger.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\lab_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\lab_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\lab_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\lab_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\tools229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\tools229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\tools229.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\tools229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\drive229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\drive229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\drive229.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\drive229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\local229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\local229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\local229.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\local229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\trim229.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\trim229.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\trim229.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\trim229.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\finishing.py" 0 failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\finishing.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\finishing.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\finishing.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\auto_timing.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\auto_timing.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\auto_timing.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\auto_timing.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\audio_sync.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\audio_sync.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\audio_sync.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\audio_sync.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\media21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\media21.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\media21.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\media21.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\video_reader.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\video_reader.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\video_reader.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\video_reader.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\feedback14.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\feedback14.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\feedback14.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\feedback14.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\gpt_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\gpt_review.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\gpt_review.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\gpt_review.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\parts15.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\parts15.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\parts15.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\parts15.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\subtitle_detector.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\subtitle_detector.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\subtitle_detector.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\subtitle_detector.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\translate.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\translate.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\translate.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\translate.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\video_exporter.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\video_exporter.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\video_exporter.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\video_exporter.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\portable16.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\portable16.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\portable16.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\portable16.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\properties17.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\properties17.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\properties17.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\properties17.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\ocr_engine.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\ocr_engine.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\ocr_engine.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\ocr_engine.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\offline_nmt.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\offline_nmt.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\offline_nmt.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\offline_nmt.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\performance18.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\performance18.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\performance18.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\performance18.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\separate.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\separate.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\separate.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\separate.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\book27.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\book27.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\book27.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\book27.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\reader28.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\reader28.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\reader28.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\reader28.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\profiles28.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\profiles28.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\profiles28.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\profiles28.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\link28.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\link28.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\link28.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\link28.py" 0 failed
  IfFileExists "$INSTDIR\_internal\core\precision.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\precision.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\precision.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\precision.py" 0 failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  File "..\core\pool.py"
  IfErrors failed
  File "..\core\health.py"
  IfErrors failed
  File "..\core\reader28.py"
  IfErrors failed
  File "..\core\profiles28.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\link28.py" 0 +3
  Delete "$INSTDIR\_internal\core\link28.py"
  IfErrors failed
  File "..\core\precision.py"
  IfErrors failed
  File "..\core\book27.py"
  IfErrors failed
  File "..\core\projects25.py"
  IfErrors failed
  File "..\core\quick24.py"
  IfErrors failed
  File "..\core\separate.py"
  IfErrors failed
  File "..\core\performance18.py"
  IfErrors failed
  File "..\core\offline_nmt.py"
  IfErrors failed
  File "..\core\ocr_engine.py"
  IfErrors failed
  File "..\core\properties17.py"
  IfErrors failed
  File "..\core\portable16.py"
  IfErrors failed
  File "..\core\video_exporter.py"
  IfErrors failed
  File "..\core\translate.py"
  IfErrors failed
  File "..\core\subtitle_detector.py"
  IfErrors failed
  File "..\core\parts15.py"
  IfErrors failed
  File "..\core\gpt_review.py"
  IfErrors failed
  File "..\core\feedback14.py"
  IfErrors failed
  File "..\core\video_reader.py"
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
  IfFileExists "$INSTDIR\_internal\core\drive229.py" 0 +3
  Delete "$INSTDIR\_internal\core\drive229.py"
  IfErrors failed
  File "..\core\local229.py"
  IfErrors failed
  File "..\core\trim229.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\tts\pronunciation.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\pronunciation.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\pronunciation.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\pronunciation.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\tts_cache.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\tts_cache.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\tts_cache.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\tts_cache.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\local18.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\local18.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\local18.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\local18.py" 0 failed
  IfFileExists "$INSTDIR\_internal\tts\multi.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\multi.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\multi.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\multi.py" 0 failed
  SetOutPath "$INSTDIR\_internal\tts"
  IfErrors failed
  File "..\tts\multi.py"
  IfErrors failed
  File "..\tts\local18.py"
  IfErrors failed
  File "..\tts\tts_cache.py"
  IfErrors failed
  File "..\tts\pronunciation.py"
  IfErrors failed
  File "..\tts\edge_pool.py"
  IfErrors failed
  File "..\tts\voice_manager.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\resume13.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\resume13.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\resume13.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\resume13.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\voice_studio_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\voice_studio_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\voice_studio_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\voice_studio_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\process15.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\process15.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\process15.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\process15.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\subtitle_ocr_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\subtitle_ocr_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\subtitle_ocr_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\subtitle_ocr_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\project16.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\project16.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\project16.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\project16.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\property_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\property_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\property_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\property_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\auto27.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\auto27.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\auto27.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\auto27.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\dictionary30.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\dictionary30.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\dictionary30.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\dictionary30.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\book_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\book_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\book_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\book_tab.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\appearance28.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\appearance28.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\appearance28.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\appearance28.py" 0 failed
  IfFileExists "$INSTDIR\_internal\app\english28.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\english28.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\english28.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\english28.py" 0 failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  File "..\app\appearance28.py"
  IfErrors failed
  File "..\app\english28.py"
  IfErrors failed
  File "..\app\book_tab.py"
  IfErrors failed
  File "..\app\dictionary30.py"
  IfErrors failed
  File "..\app\auto27.py"
  IfErrors failed
  File "..\app\property_tab.py"
  IfErrors failed
  File "..\app\project16.py"
  IfErrors failed
  File "..\app\subtitle_ocr_tab.py"
  IfErrors failed
  File "..\app\process15.py"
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
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\review_dialog.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\review_dialog.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\review_dialog.py" 0 failed
  File "..\app\review_dialog.py"
  IfErrors failed
  File "..\app\main_window.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\audio_mixer_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\audio_mixer_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\audio_mixer_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\audio_mixer_tab.py" 0 failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  File "..\app\audio_mixer_tab.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\review33.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\review33.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\review33.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\review33.py" 0 failed
  File "..\app\review33.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\import_video_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\import_video_tab.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\import_video_tab.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\import_video_tab.py" 0 failed
  File "..\app\import_video_tab.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\transcript33.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\transcript33.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\transcript33.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\transcript33.py" 0 failed
  File "..\core\transcript33.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\viet_read.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\viet_read.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\viet_read.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\viet_read.py" 0 failed
  File "..\core\viet_read.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\multiline34.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\multiline34.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\multiline34.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\multiline34.py" 0 failed
  File "..\core\multiline34.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\continuity.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\continuity.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\continuity.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\continuity.py" 0 failed
  File "..\core\continuity.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\foreign35.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\foreign35.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\foreign35.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\foreign35.py" 0 failed
  File "..\core\foreign35.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\editor35.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\editor35.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\editor35.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\editor35.py" 0 failed
  File "..\app\editor35.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\queue30.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\queue30.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\queue30.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\queue30.py" 0 failed
  File "..\core\queue30.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\google_modes.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\google_modes.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\google_modes.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\google_modes.py" 0 failed
  File "..\core\google_modes.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\dashboard30.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\dashboard30.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\dashboard30.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\dashboard30.py" 0 failed
  File "..\app\dashboard30.py"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\defaults.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\defaults.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\defaults.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\defaults.py" 0 failed
  File "..\app\defaults.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\runner30.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\runner30.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\runner30.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\runner30.py" 0 failed
  File "..\app\runner30.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\cleaning302_ui.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\cleaning302_ui.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\cleaning302_ui.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\cleaning302_ui.py" 0 failed
  File "..\app\cleaning302_ui.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\cleaning302.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\cleaning302.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\cleaning302.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\cleaning302.py" 0 failed
  File "..\core\cleaning302.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\cleaning_rules302.json" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\cleaning_rules302.json" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\cleaning_rules302.json" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\cleaning_rules302.json" 0 failed
  File "..\core\cleaning_rules302.json"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\import310.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\import310.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\import310.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\import310.py" 0 failed
  File "..\app\import310.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\tts\azure_tts.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\azure_tts.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\azure_tts.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\azure_tts.py" 0 failed
  File "..\tts\azure_tts.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\tts\google_tts.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\google_tts.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\tts\google_tts.py" "$INSTDIR\backup_before_3.1.8\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\tts\google_tts.py" 0 failed
  File "..\tts\google_tts.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\transcript310.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\transcript310.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\transcript310.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\transcript310.py" 0 failed
  File "..\core\transcript310.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\app\english312.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\english312.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\app\english312.py" "$INSTDIR\backup_before_3.1.8\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\app\english312.py" 0 failed
  File "..\app\english312.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\english312.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\english312.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\english312.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\english312.py" 0 failed
  File "..\core\english312.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\restore314.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\restore314.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\restore314.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\restore314.py" 0 failed
  File "..\core\restore314.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\rules314.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\rules314.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\rules314.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\rules314.py" 0 failed
  File "..\core\rules314.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\context315.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\context315.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\context315.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\context315.py" 0 failed
  File "..\core\context315.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\duplicates317.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\duplicates317.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\duplicates317.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\duplicates317.py" 0 failed
  File "..\core\duplicates317.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\no_ids.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\no_ids.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\no_ids.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\no_ids.py" 0 failed
  File "..\core\no_ids.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  IfErrors failed
  IfFileExists "$INSTDIR\_internal\core\subtitle_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\subtitle_manager.py" +4 0
  CopyFiles /SILENT "$INSTDIR\_internal\core\subtitle_manager.py" "$INSTDIR\backup_before_3.1.8\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_3.1.8\core\subtitle_manager.py" 0 failed
  File "..\core\subtitle_manager.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "3.1.8"
  IfErrors failed
  MessageBox MB_OK "Đã cập nhật Video Dubber Pro lên 3.1.8."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật đầy đủ. Đóng ứng dụng rồi chạy lại. Bản sao mã cũ ở backup_before_3.1.8."
    Abort
  done:
SectionEnd
