# Báo cáo Phase 7 — triển khai có kiểm soát

Nền: `main` @ `536782d` (3.1.8). Nhánh: `feature/phase7-optimization`. Chưa merge, chưa phát hành. Quay lui: dùng lại `536782d`, hoặc `git revert` từng commit.

Phần lớn thay đổi đã viết ở Phase 2-6; Phase 7 chia thành commit nhỏ, sửa lỗi đóng gói (B01) và hoàn thiện tài liệu. Đợt này không thêm thay đổi mới cho pipeline, hiệu năng hay giao diện.

## Theo commit

Mỗi commit đã được kiểm tra: `import app.main_window` không lỗi và các test mới có tại thời điểm đó đạt.

### 1. `fix(tts)`: giọng im lặng là lỗi
- File: `tts/tts_cache.py`, `tts/voice_manager.py`, `tts/local18.py`, `tts/edge_pool.py`, `core/reader28.py`
- Vấn đề (B03): file WAV hợp lệ nhưng im lặng được lưu cache.
- Cách làm: `spoken()` = kiểm tra WAV cũ, cộng yêu cầu có tín hiệu khi câu có chữ hoặc số.
- Test: `test_pipeline.py`, `test_qa_tts.py` (engine giả) — đạt.
- Có thể hồi quy: engine trả im lặng có chủ ý cho một từ sẽ bị báo lỗi và đọc lại.

### 2. `fix(sync)`: cache căn tốc độ theo nội dung giọng
- File: `core/pool.py` (mới), `core/audio_sync.py`, `core/quick24.py`, `tests/test_fit_cache.py`, `tests/test_quick24.py`
- Vấn đề (B02, B04): dùng lại `.fit.wav` cũ sau khi tạo lại giọng; Low Memory không giới hạn tiến trình.
- Cách làm: SHA-256 của giọng nằm trong khoá; chạy song song tối đa 4, Low Memory 1-2.
- Test: `test_fit_cache.py`, `test_pipeline.py`, `test_quick24.py` — đạt.
- Có thể hồi quy: `.fit.wav` cũ được tạo lại một lần; khi song song, tiến độ hiển thị khác.

### 3. `fix(pipeline)`: ổ đĩa và file tạm
- File: `core/audio_mixer.py`, `core/video_exporter.py`, `core/subtitle_manager.py`, `app/audio_mixer_tab.py`, `tests/test_pipeline.py`, `tests/test_modes301.py`
- Vấn đề (B05): file gain lớn gấp đôi, ước tính dung lượng sai, file MDX dở dang, file tạm sót lại.
- Test: `test_pipeline.py`, `test_qa_media.py`, `test_qa_recovery.py` — đạt.
- Có thể hồi quy: ước tính dung lượng khác trước, có thể báo thiếu chỗ ở ngưỡng khác.

### 4. `feat(desktop)`
- File: `core/health.py` (mới), `core/feedback14.py`, `tts/multi.py`, `app/appearance28.py`, `app/export_tab.py`, `app/workspace.py`
- Vấn đề (B06): thiếu thành phần không báo, quên thư mục xuất, đọc lại file giọng 2 MB cho mỗi câu.
- Test: `test_desktop.py` (vào ở commit 5), `test_baseline_ui.py` — đạt.
- Có thể hồi quy: cảnh báo thiếu tệp có thể báo thừa nếu bản cài khác cấu trúc chuẩn.

### 5. `feat(queue)`
- File: `core/queue30.py`, `app/dashboard30.py`, `app/runner30.py`, `app/main_window.py`, `tests/test_desktop.py`, `tests/test_queue_flow.py`
- Nội dung: tổng thời gian chạy, thêm lượt MP4 từ giọng đã xong, báo câu đọc lấn.
- Test: `test_queue_flow.py`, `test_desktop.py` — đạt.
- Có thể hồi quy: dòng trạng thái và báo cáo hàng đợi dài hơn.

### 6. `fix(packaging)`
- File: `packaging/Update_3.1.8.nsi`, `tests/test_update_manifest.py`, `tests/baseline_modules.json`
- Vấn đề (B01): gói cập nhật thiếu 2 module mới, app sẽ không mở được.
- Test: test mới lỗi khi bỏ bản sửa, đạt khi có; `makensis` 3.09 biên dịch được; mọi file runtime đã đổi đều nằm trong danh sách chép.
- Có thể hồi quy: gói dựng từ nhánh này vẫn mang số 3.1.8 (B13). Bộ cài chưa chạy trên Windows.

### 7-8. `test` và `docs`
- File: `.github/`, `pyproject.toml`, `requirements-dev.txt`, `scripts/`, `tests/`, `docs/`, `README.md`
- Không đổi mã chạy của app.

## Kết quả cuối (Linux, không có model thật)

| Kiểm tra | Kết quả |
|---|---|
| `scripts/check_features.py` | đạt: 55 unittest, 158 pytest, 1 bỏ chọn |
| `check_preservation.py --base origin/main` | đạt (37 tính năng liên kết, 403 định nghĩa test cũ); không chạy test |
| ruff / mypy | đạt / không lỗi trong 83 file |
| Toàn bộ 94 file test, từng file, giới hạn 60 giây | 50 đạt, 44 lỗi hoặc treo; danh sách lỗi giống lượt chạy trước, chỉ thêm 1 file mới đạt |
| pip-audit | `pillow 13.0.0` CVE-2026-137940; `pip` của môi trường kiểm thử; lượt trước còn có `sentencepiece` (B07) |

44 file lỗi chủ yếu do thiếu model/runtime, một số test đã lỗi thời hoặc treo ở hộp thoại, một số chưa xác định được nguyên nhân (xem `QA_REPORT.md`). Không coi là đạt.

**Chưa chạy:** Windows, VieNeu/PP-OCRv5 thật, API trả phí, GitHub Actions, cài gói cập nhật lên máy thật.
