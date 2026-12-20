Unicode true
SetCompressor zlib
Name "Vietnamese Subtitle AI Dubber Pro 2.2.6"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.2.6.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.2.6"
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
  MessageBox MB_OKCANCEL "Hãy lưu dự án và đóng Video Dubber trước khi cập nhật lên 2.2.6." IDOK proceed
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
  StrCmp $0 "2.2.3" supported
  StrCmp $0 "2.2.4" supported
  StrCmp $0 "2.2.5" supported
  StrCmp $0 "2.2.6" supported
  StrCmp $0 "" supported
  MessageBox MB_OK "Chỉ áp dụng cho phiên bản 2.2.0, 2.2.1, 2.2.2, 2.2.3, 2.2.4, 2.2.5 hoặc 2.2.6."
  Abort
  supported:
  ClearErrors
  SetOverwrite on
  CreateDirectory "$INSTDIR\backup_before_2.2.6"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  CreateDirectory "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$OUTDIR\Mau_lenh_VietCheck_v6.txt" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\Mau_lenh_VietCheck_v6.txt" +4 0
  CopyFiles /SILENT "$OUTDIR\Mau_lenh_VietCheck_v6.txt" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\Mau_lenh_VietCheck_v6.txt" 0 failed
  File "..\app\Mau_lenh_VietCheck_v6.txt"
  IfErrors failed
  IfFileExists "$OUTDIR\Skill_VietCheck_v6.md" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\Skill_VietCheck_v6.md" +4 0
  CopyFiles /SILENT "$OUTDIR\Skill_VietCheck_v6.md" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\Skill_VietCheck_v6.md" 0 failed
  File "..\app\Skill_VietCheck_v6.md"
  IfErrors failed
  IfFileExists "$OUTDIR\__init__.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\__init__.py" +4 0
  CopyFiles /SILENT "$OUTDIR\__init__.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\__init__.py" 0 failed
  File "..\app\__init__.py"
  IfErrors failed
  IfFileExists "$OUTDIR\ai_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\ai_manager.py" +4 0
  CopyFiles /SILENT "$OUTDIR\ai_manager.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\ai_manager.py" 0 failed
  File "..\app\ai_manager.py"
  IfErrors failed
  IfFileExists "$OUTDIR\ai_setup.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\ai_setup.py" +4 0
  CopyFiles /SILENT "$OUTDIR\ai_setup.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\ai_setup.py" 0 failed
  File "..\app\ai_setup.py"
  IfErrors failed
  IfFileExists "$OUTDIR\audio_mixer_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\audio_mixer_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\audio_mixer_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\audio_mixer_tab.py" 0 failed
  File "..\app\audio_mixer_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\chat_txt.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\chat_txt.py" +4 0
  CopyFiles /SILENT "$OUTDIR\chat_txt.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\chat_txt.py" 0 failed
  File "..\app\chat_txt.py"
  IfErrors failed
  IfFileExists "$OUTDIR\defaults.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\defaults.py" +4 0
  CopyFiles /SILENT "$OUTDIR\defaults.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\defaults.py" 0 failed
  File "..\app\defaults.py"
  IfErrors failed
  IfFileExists "$OUTDIR\export_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\export_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\export_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\export_tab.py" 0 failed
  File "..\app\export_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\filter_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\filter_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\filter_dialog.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\filter_dialog.py" 0 failed
  File "..\app\filter_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\gpt_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\gpt_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\gpt_dialog.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\gpt_dialog.py" 0 failed
  File "..\app\gpt_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\import_video_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\import_video_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\import_video_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\import_video_tab.py" 0 failed
  File "..\app\import_video_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\lab_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\lab_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\lab_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\lab_tab.py" 0 failed
  File "..\app\lab_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\main_window.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\main_window.py" +4 0
  CopyFiles /SILENT "$OUTDIR\main_window.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\main_window.py" 0 failed
  File "..\app\main_window.py"
  IfErrors failed
  IfFileExists "$OUTDIR\merger.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\merger.py" +4 0
  CopyFiles /SILENT "$OUTDIR\merger.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\merger.py" 0 failed
  File "..\app\merger.py"
  IfErrors failed
  IfFileExists "$OUTDIR\options22.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\options22.py" +4 0
  CopyFiles /SILENT "$OUTDIR\options22.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\options22.py" 0 failed
  File "..\app\options22.py"
  IfErrors failed
  IfFileExists "$OUTDIR\review_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\review_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\review_dialog.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\review_dialog.py" 0 failed
  File "..\app\review_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\studio21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\studio21.py" +4 0
  CopyFiles /SILENT "$OUTDIR\studio21.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\studio21.py" 0 failed
  File "..\app\studio21.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_editor_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\subtitle_editor_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_editor_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\subtitle_editor_tab.py" 0 failed
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_ocr_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\subtitle_ocr_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_ocr_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\subtitle_ocr_tab.py" 0 failed
  File "..\app\subtitle_ocr_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\translate_dialog.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\translate_dialog.py" +4 0
  CopyFiles /SILENT "$OUTDIR\translate_dialog.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\translate_dialog.py" 0 failed
  File "..\app\translate_dialog.py"
  IfErrors failed
  IfFileExists "$OUTDIR\voice_studio_tab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\voice_studio_tab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\voice_studio_tab.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\voice_studio_tab.py" 0 failed
  File "..\app\voice_studio_tab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\widgets.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\widgets.py" +4 0
  CopyFiles /SILENT "$OUTDIR\widgets.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\widgets.py" 0 failed
  File "..\app\widgets.py"
  IfErrors failed
  IfFileExists "$OUTDIR\workspace.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\workspace.py" +4 0
  CopyFiles /SILENT "$OUTDIR\workspace.py" "$INSTDIR\backup_before_2.2.6\app"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\app\workspace.py" 0 failed
  File "..\app\workspace.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  CreateDirectory "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$OUTDIR\__init__.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\__init__.py" +4 0
  CopyFiles /SILENT "$OUTDIR\__init__.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\__init__.py" 0 failed
  File "..\core\__init__.py"
  IfErrors failed
  IfFileExists "$OUTDIR\adaptive.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\adaptive.py" +4 0
  CopyFiles /SILENT "$OUTDIR\adaptive.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\adaptive.py" 0 failed
  File "..\core\adaptive.py"
  IfErrors failed
  IfFileExists "$OUTDIR\ai_inventory.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\ai_inventory.py" +4 0
  CopyFiles /SILENT "$OUTDIR\ai_inventory.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\ai_inventory.py" 0 failed
  File "..\core\ai_inventory.py"
  IfErrors failed
  IfFileExists "$OUTDIR\ai_storage.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\ai_storage.py" +4 0
  CopyFiles /SILENT "$OUTDIR\ai_storage.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\ai_storage.py" 0 failed
  File "..\core\ai_storage.py"
  IfErrors failed
  IfFileExists "$OUTDIR\audio_mixer.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\audio_mixer.py" +4 0
  CopyFiles /SILENT "$OUTDIR\audio_mixer.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\audio_mixer.py" 0 failed
  File "..\core\audio_mixer.py"
  IfErrors failed
  IfFileExists "$OUTDIR\audio_sync.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\audio_sync.py" +4 0
  CopyFiles /SILENT "$OUTDIR\audio_sync.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\audio_sync.py" 0 failed
  File "..\core\audio_sync.py"
  IfErrors failed
  IfFileExists "$OUTDIR\auto_timing.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\auto_timing.py" +4 0
  CopyFiles /SILENT "$OUTDIR\auto_timing.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\auto_timing.py" 0 failed
  File "..\core\auto_timing.py"
  IfErrors failed
  IfFileExists "$OUTDIR\builtin_qwen.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\builtin_qwen.py" +4 0
  CopyFiles /SILENT "$OUTDIR\builtin_qwen.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\builtin_qwen.py" 0 failed
  File "..\core\builtin_qwen.py"
  IfErrors failed
  IfFileExists "$OUTDIR\chinese.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\chinese.py" +4 0
  CopyFiles /SILENT "$OUTDIR\chinese.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\chinese.py" 0 failed
  File "..\core\chinese.py"
  IfErrors failed
  IfFileExists "$OUTDIR\context_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\context_review.py" +4 0
  CopyFiles /SILENT "$OUTDIR\context_review.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\context_review.py" 0 failed
  File "..\core\context_review.py"
  IfErrors failed
  IfFileExists "$OUTDIR\continuity.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\continuity.py" +4 0
  CopyFiles /SILENT "$OUTDIR\continuity.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\continuity.py" 0 failed
  File "..\core\continuity.py"
  IfErrors failed
  IfFileExists "$OUTDIR\deep.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\deep.py" +4 0
  CopyFiles /SILENT "$OUTDIR\deep.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\deep.py" 0 failed
  File "..\core\deep.py"
  IfErrors failed
  IfFileExists "$OUTDIR\export_names.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\export_names.py" +4 0
  CopyFiles /SILENT "$OUTDIR\export_names.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\export_names.py" 0 failed
  File "..\core\export_names.py"
  IfErrors failed
  IfFileExists "$OUTDIR\finishing.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\finishing.py" +4 0
  CopyFiles /SILENT "$OUTDIR\finishing.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\finishing.py" 0 failed
  File "..\core\finishing.py"
  IfErrors failed
  IfFileExists "$OUTDIR\frame_stream.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\frame_stream.py" +4 0
  CopyFiles /SILENT "$OUTDIR\frame_stream.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\frame_stream.py" 0 failed
  File "..\core\frame_stream.py"
  IfErrors failed
  IfFileExists "$OUTDIR\google_modes.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\google_modes.py" +4 0
  CopyFiles /SILENT "$OUTDIR\google_modes.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\google_modes.py" 0 failed
  File "..\core\google_modes.py"
  IfErrors failed
  IfFileExists "$OUTDIR\gpt_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\gpt_review.py" +4 0
  CopyFiles /SILENT "$OUTDIR\gpt_review.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\gpt_review.py" 0 failed
  File "..\core\gpt_review.py"
  IfErrors failed
  IfFileExists "$OUTDIR\lab.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\lab.py" +4 0
  CopyFiles /SILENT "$OUTDIR\lab.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\lab.py" 0 failed
  File "..\core\lab.py"
  IfErrors failed
  IfFileExists "$OUTDIR\local_review.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\local_review.py" +4 0
  CopyFiles /SILENT "$OUTDIR\local_review.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\local_review.py" 0 failed
  File "..\core\local_review.py"
  IfErrors failed
  IfFileExists "$OUTDIR\media21.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\media21.py" +4 0
  CopyFiles /SILENT "$OUTDIR\media21.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\media21.py" 0 failed
  File "..\core\media21.py"
  IfErrors failed
  IfFileExists "$OUTDIR\no_ids.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\no_ids.py" +4 0
  CopyFiles /SILENT "$OUTDIR\no_ids.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\no_ids.py" 0 failed
  File "..\core\no_ids.py"
  IfErrors failed
  IfFileExists "$OUTDIR\noise.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\noise.py" +4 0
  CopyFiles /SILENT "$OUTDIR\noise.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\noise.py" 0 failed
  File "..\core\noise.py"
  IfErrors failed
  IfFileExists "$OUTDIR\ocr_engine.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\ocr_engine.py" +4 0
  CopyFiles /SILENT "$OUTDIR\ocr_engine.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\ocr_engine.py" 0 failed
  File "..\core\ocr_engine.py"
  IfErrors failed
  IfFileExists "$OUTDIR\precision.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\precision.py" +4 0
  CopyFiles /SILENT "$OUTDIR\precision.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\precision.py" 0 failed
  File "..\core\precision.py"
  IfErrors failed
  IfFileExists "$OUTDIR\proof.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\proof.py" +4 0
  CopyFiles /SILENT "$OUTDIR\proof.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\proof.py" 0 failed
  File "..\core\proof.py"
  IfErrors failed
  IfFileExists "$OUTDIR\reading_range.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\reading_range.py" +4 0
  CopyFiles /SILENT "$OUTDIR\reading_range.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\reading_range.py" 0 failed
  File "..\core\reading_range.py"
  IfErrors failed
  IfFileExists "$OUTDIR\separate.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\separate.py" +4 0
  CopyFiles /SILENT "$OUTDIR\separate.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\separate.py" 0 failed
  File "..\core\separate.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_detector.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_detector.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_detector.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_detector.py" 0 failed
  File "..\core\subtitle_detector.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_manager.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_manager.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_manager.py" 0 failed
  File "..\core\subtitle_manager.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_processor.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_processor.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_processor.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_processor.py" 0 failed
  File "..\core\subtitle_processor.py"
  IfErrors failed
  IfFileExists "$OUTDIR\subtitle_timing.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_timing.py" +4 0
  CopyFiles /SILENT "$OUTDIR\subtitle_timing.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\subtitle_timing.py" 0 failed
  File "..\core\subtitle_timing.py"
  IfErrors failed
  IfFileExists "$OUTDIR\transcript_cleanup.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\transcript_cleanup.py" +4 0
  CopyFiles /SILENT "$OUTDIR\transcript_cleanup.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\transcript_cleanup.py" 0 failed
  File "..\core\transcript_cleanup.py"
  IfErrors failed
  IfFileExists "$OUTDIR\translate.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\translate.py" +4 0
  CopyFiles /SILENT "$OUTDIR\translate.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\translate.py" 0 failed
  File "..\core\translate.py"
  IfErrors failed
  IfFileExists "$OUTDIR\user_filters.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\user_filters.py" +4 0
  CopyFiles /SILENT "$OUTDIR\user_filters.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\user_filters.py" 0 failed
  File "..\core\user_filters.py"
  IfErrors failed
  IfFileExists "$OUTDIR\video_exporter.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\video_exporter.py" +4 0
  CopyFiles /SILENT "$OUTDIR\video_exporter.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\video_exporter.py" 0 failed
  File "..\core\video_exporter.py"
  IfErrors failed
  IfFileExists "$OUTDIR\video_reader.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\video_reader.py" +4 0
  CopyFiles /SILENT "$OUTDIR\video_reader.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\video_reader.py" 0 failed
  File "..\core\video_reader.py"
  IfErrors failed
  IfFileExists "$OUTDIR\viet_read.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\viet_read.py" +4 0
  CopyFiles /SILENT "$OUTDIR\viet_read.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\viet_read.py" 0 failed
  File "..\core\viet_read.py"
  IfErrors failed
  IfFileExists "$OUTDIR\vietcheck.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\vietcheck.py" +4 0
  CopyFiles /SILENT "$OUTDIR\vietcheck.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\vietcheck.py" 0 failed
  File "..\core\vietcheck.py"
  IfErrors failed
  IfFileExists "$OUTDIR\watermark.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\watermark.py" +4 0
  CopyFiles /SILENT "$OUTDIR\watermark.py" "$INSTDIR\backup_before_2.2.6\core"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\core\watermark.py" 0 failed
  File "..\core\watermark.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\core"
  File "..\core\offline_nmt.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal"
  File /r "..\nmt_runtime\*"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\models\offline_translation"
  File /r "..\models\offline_translation\*"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\tts"
  CreateDirectory "$INSTDIR\backup_before_2.2.6\tts"
  IfErrors failed
  IfFileExists "$OUTDIR\multi.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\tts\multi.py" +4 0
  CopyFiles /SILENT "$OUTDIR\multi.py" "$INSTDIR\backup_before_2.2.6\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\tts\multi.py" 0 failed
  File "..\tts\multi.py"
  IfErrors failed
  IfFileExists "$OUTDIR\tts_cache.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\tts\tts_cache.py" +4 0
  CopyFiles /SILENT "$OUTDIR\tts_cache.py" "$INSTDIR\backup_before_2.2.6\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\tts\tts_cache.py" 0 failed
  File "..\tts\tts_cache.py"
  IfErrors failed
  IfFileExists "$OUTDIR\voice_manager.py" 0 +5
  IfFileExists "$INSTDIR\backup_before_2.2.6\tts\voice_manager.py" +4 0
  CopyFiles /SILENT "$OUTDIR\voice_manager.py" "$INSTDIR\backup_before_2.2.6\tts"
  IfErrors failed
  IfFileExists "$INSTDIR\backup_before_2.2.6\tts\voice_manager.py" 0 failed
  File "..\tts\voice_manager.py"
  IfErrors failed
  File "..\tts\edge_pool.py"
  IfErrors failed
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.2.6"
  MessageBox MB_OK "Đã cập nhật 2.2.6. Mở app và chọn số luồng theo từng bộ đọc trong Giọng AI."
  Goto done
  failed:
    MessageBox MB_OK "Chưa thể cập nhật. Đóng ứng dụng rồi chạy lại."
    Abort
  done:
SectionEnd
