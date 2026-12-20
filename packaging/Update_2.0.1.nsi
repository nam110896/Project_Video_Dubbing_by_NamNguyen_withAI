Unicode true
Name "Vietnamese Subtitle AI Dubber Pro 2.0.1"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_2.0.1.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 2.0.1"
Page instfiles
Function .onInit
  IfFileExists "$INSTDIR\VietnameseSubtitleAIDubberPro.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\import_video_tab.py" 0 missing
  IfFileExists "$INSTDIR\_internal\core\ocr_engine.py" 0 missing
  IfFileExists "$INSTDIR\_internal\bin\ffmpeg.exe" 0 missing
  MessageBox MB_OKCANCEL "Hãy lưu dự án, dừng quét và đóng ứng dụng trước khi nhấn OK. Bản 2.0.1 thêm quét mỗi giây, lọc ký hiệu và gộp lời thoại trùng sau khi AI duyệt." IDOK proceed
  Abort
  missing:
    MessageBox MB_OK "Không tìm thấy ứng dụng gốc. Vui lòng cài Vietnamese Subtitle AI Dubber Pro 1.0 trước."
    Abort
  proceed:
FunctionEnd
Section
  SetOverwrite on
  ClearErrors
  SetOutPath "$INSTDIR\_internal\core"
  File "..\core\ai_inventory.py"
  File "..\core\audio_mixer.py"
  File "..\core\audio_sync.py"
  File "..\core\ai_storage.py"
  File "..\core\builtin_qwen.py"
  File "..\core\user_filters.py"
  File "..\core\watermark.py"
  File "..\core\noise.py"
  File "..\core\transcript_cleanup.py"
  File "..\core\translate.py"
  File "..\core\local_review.py"
  File "..\core\auto_timing.py"
  File "..\core\viet_read.py"
  File "..\core\proof.py"
  File "..\core\context_review.py"
  File "..\core\gpt_review.py"
  File "..\core\ocr_engine.py"
  File "..\core\adaptive.py"
  File "..\core\finishing.py"
  File "..\core\video_exporter.py"
  File "..\core\subtitle_manager.py"
  File "..\core\frame_stream.py"
  File "..\core\continuity.py"
  File "..\core\video_reader.py"
  File "..\core\subtitle_detector.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\models"
  File "..\models\tessdata_fast_LICENSE.txt"
  File "..\models\chi_sim.traineddata"
  File "..\models\chi_tra.traineddata"
  File "..\models\eng.traineddata"
  File "..\models\jpn.traineddata"
  File "..\models\kor.traineddata"
  File "..\models\vie_best.traineddata"
  File "..\models\model_manifest.json"
  File "..\models\viet_rank_NOTICE.txt"
  File "..\models\viet_rank.json"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\tts"
  File "..\tts\voice_manager.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  File "..\app\ai_manager.py"
  File "..\app\audio_mixer_tab.py"
  File "..\app\ai_setup.py"
  File "..\app\filter_dialog.py"
  File "..\app\export_tab.py"
  File "..\app\translate_dialog.py"
  File "..\app\voice_studio_tab.py"
  File "..\app\main_window.py"
  File "..\app\review_dialog.py"
  File "..\app\gpt_dialog.py"
  File "..\app\import_video_tab.py"
  File "..\app\subtitle_ocr_tab.py"
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\bin\qwen"
  File "..\bin\qwen\*.*"
  IfErrors failed
  SetOutPath "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "2.0.1"
  WriteRegStr HKCU "Software\VietDubPro\AI" "SetupDir" "$EXEDIR"
  MessageBox MB_YESNO "Mở ứng dụng và kiểm tra AI có sẵn trên máy và trong thư mục này? Không tự tải dữ liệu." IDNO done
  Exec '"$INSTDIR\VietnameseSubtitleAIDubberPro.exe" --setup-ai'
  Goto done
  failed:
    MessageBox MB_OK "Cập nhật chưa hoàn tất. Đóng ứng dụng rồi chạy lại bản cập nhật."
    Abort
  done:
SectionEnd
