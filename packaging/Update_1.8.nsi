Unicode true
Name "Vietnamese Subtitle AI Dubber Pro 1.8"
OutFile "..\dist\VietnameseSubtitleAIDubberPro_Update_1.8.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
Icon "..\assets\app.ico"
Caption "Vietnamese Subtitle AI Dubber Pro 1.8"
Page instfiles
Function .onInit
  IfFileExists "$INSTDIR\VietnameseSubtitleAIDubberPro.exe" 0 missing
  IfFileExists "$INSTDIR\_internal\app\import_video_tab.py" 0 missing
  IfFileExists "$INSTDIR\_internal\core\ocr_engine.py" 0 missing
  IfFileExists "$INSTDIR\_internal\bin\ffmpeg.exe" 0 missing
  MessageBox MB_OKCANCEL "Hãy lưu dự án, dừng quét và đóng ứng dụng trước khi nhấn OK. Bản 1.8 thêm AI miễn phí trong Biên tập. Cài Ollama và tải mô hình một lần trước khi dùng tính năng này." IDOK proceed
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
  File "..\models\vie_best.traineddata"
  File "..\models\model_manifest.json"
  File "..\models\viet_rank_NOTICE.txt"
  File "..\models\viet_rank.json"
  IfErrors failed
  SetOutPath "$INSTDIR\_internal\app"
  File "..\app\voice_studio_tab.py"
  File "..\app\main_window.py"
  File "..\app\review_dialog.py"
  File "..\app\gpt_dialog.py"
  File "..\app\import_video_tab.py"
  File "..\app\subtitle_ocr_tab.py"
  File "..\app\subtitle_editor_tab.py"
  IfErrors failed
  SetOutPath "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\VietnameseSubtitleAIDubberPro" "DisplayVersion" "1.8"
  MessageBox MB_YESNO "Đã cập nhật lên 1.8. Mở ứng dụng ngay?" IDNO done
  Exec '"$INSTDIR\VietnameseSubtitleAIDubberPro.exe"'
  Goto done
  failed:
    MessageBox MB_OK "Cập nhật chưa hoàn tất. Đóng ứng dụng rồi chạy lại bản cập nhật."
    Abort
  done:
SectionEnd
