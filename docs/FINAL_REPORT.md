# Báo cáo nghiệm thu cuối

Ngày 23/12/2026. Nền `main` @ `536782d` (3.1.8), nhánh `feature/phase7-optimization`.

## 1. Executive Summary

**Chưa đạt nghiệm thu đầy đủ.** Phần xuất video đã được đo và kiểm chứng trên Linux với dữ liệu tổng hợp. Chưa kiểm chứng: Windows, model thật (OCR, dịch, VieNeu), và đóng gói Windows.

| Tiêu chí | Kết quả | Bằng chứng / phần thiếu |
|---|---|---|
| Ghi tài liệu kiến trúc | Đạt | `ARCHITECTURE.md` |
| Kiểm kê tính năng | Đạt | `FEATURE_INVENTORY.md` |
| Lỗi nghiêm trọng được sửa hoặc ghi lại | Đạt | B01 đã sửa; rà soát có chọn lọc, không phải toàn bộ |
| Đo điểm nghẽn hiệu năng | Một phần | Chỉ đo đường xuất video; chưa đo nạp model, OCR, dịch, TTS |
| Triển khai tối ưu liên quan | Đạt cho đường xuất | Mã hoá AAC/lọc âm đường thường vẫn là phần lớn nhất |
| Cấu trúc phụ đề nguyên vẹn | Đạt (tự động) | Test nhập/xuất; dịch dùng dịch vụ giả |
| Chất lượng lồng tiếng không giảm | Một phần | Âm thanh và hình xuất ra trùng MD5 với `main`; chưa nghe giọng VieNeu thật |
| Đồng bộ tiếng/hình | Đạt với dữ liệu tổng hợp | Lệch tối đa 0,2 ms đến 120 phút |
| Xử lý video dài | Một phần | Xuất 60 và 120 phút; OCR/dịch/TTS trên video dài chưa thử |
| Giao diện phản hồi khi xử lý | Một phần | Chỉ đo khi xuất video, Linux không màn hình |
| Hủy và khôi phục | Một phần | Hủy/chạy lại và khôi phục hàng đợi đạt; chưa thử tạm dừng giữa lúc TTS thật |
| Tính năng cũ còn đủ | Một phần | Giao diện khớp `main`; 16 tính năng UNVERIFIED, 2 PARTIALLY IMPLEMENTED |
| Test đạt hoặc lỗi được ghi lại | Đạt (đã ghi) | Toàn bộ: 50 file đạt, 44 lỗi hoặc treo |
| Đóng gói Windows | **Chưa đạt** | Chỉ biên dịch NSIS trên Linux và soát danh sách file |
| Cập nhật tài liệu | Đạt | README, CHANGELOG và `docs/` |
| Commit vào nhánh riêng | Đạt (cục bộ) | Chưa push, chưa có PR, chưa merge |

## 2. Kiến trúc ban đầu

App desktop Python 3.12 + PySide6. `main.py` mở bảng điều khiển; hàng đợi SQLite WAL chạy từng job trong tiến trình con. Luồng xử lý: OCR (PP-OCRv5/Tesseract) → thanh lọc và duyệt → dịch (CTranslate2, AI cục bộ hoặc dịch vụ) → TTS (VieNeu, Piper, Edge, Azure, Google, API cục bộ) → căn thời gian, trộn âm, xuất bằng FFmpeg. Không có ASR, không dùng GPU. Đóng gói bằng PyInstaller và NSIS. Chi tiết: `ARCHITECTURE.md`. Kiến trúc được giữ nguyên, không viết lại.

## 3. Vấn đề đã phát hiện

Danh sách và mức ưu tiên: `BACKLOG.md`. Đã sửa B01-B06. Còn mở B07-B13 (cảnh báo phụ thuộc, chưa thử Windows, test cũ lỗi, thiếu `viet_rank.json`, script Inno cũ, số phiên bản).

## 4. Tối ưu đã triển khai

- Căn tốc độ thoại và mã hoá đoạn AAC của MP4 nhanh chạy song song có giới hạn.
- File `gain.wav` một kênh; ước tính dung lượng đúng hơn.
- Cache căn tốc độ theo nội dung giọng; giọng im lặng bị loại.
- Cache danh sách giọng, chỉ đổi stylesheet khi cần.
- Thêm cảnh báo thiếu thành phần, tổng thời gian chạy, thêm lượt MP4 từ giọng đã xong.

## 5. File đã sửa

Mã chạy (22 file):
`app/`: appearance28, audio_mixer_tab, dashboard30, export_tab, main_window, runner30, workspace.
`core/`: audio_mixer, audio_sync, feedback14, health (mới), pool (mới), queue30, quick24, reader28, subtitle_manager, video_exporter.
`tts/`: edge_pool, local18, multi, tts_cache, voice_manager.

Ngoài ra: `packaging/Update_3.1.8.nsi`, CI (`.github/`), `pyproject.toml`, `requirements-dev.txt`, `scripts/`, `tests/`, `docs/`, `README.md`. Danh sách đầy đủ: `git diff --stat 536782d..HEAD`.

## 6. So sánh hiệu năng

Đo lại trên bản cuối. Linux 2 nhân, không GPU, video 640x360 tổng hợp, giọng là tín hiệu tạo sẵn. Mỗi kịch bản đo **một lần**; lần đo trước cho thấy dao động tới khoảng 30%.

| Kịch bản | Thời gian `main` → nhánh (s) | RAM đỉnh (MB) | Tệp tạm đỉnh (MB) | Đánh giá |
|---|---|---|---|---|
| 60 phút, thường | 180 → 150 | 147 → 155 | 2475 → 1869 | Nhanh hơn 17%, trong khoảng dao động |
| 60 phút, chuẩn hoá đỉnh | 182 → 158 | 147 → 153 | 3685 → 3080 | Nhanh hơn 13%, trong khoảng dao động |
| 60 phút, MP4 nhanh | 106 → 50 | 161 → 218 | 1348 → 1348 | Nhanh hơn khoảng 2 lần, tốn thêm RAM và CPU |
| 10 phút, mã hoá lại hình | 73 → 71 | 157 → 159 | 544 → 443 | Gần như không đổi |

Cả 4 cặp có MD5 âm thanh và hình đã giải mã trùng nhau.

## 7. Kết quả kiểm thử

- `check_features.py`: đạt, 55 unittest và 158 pytest (1 bỏ chọn). ruff, mypy đạt. `check_preservation.py` đạt (không chạy test).
- Toàn bộ 94 file test: 50 đạt, 44 lỗi hoặc treo. Nguyên nhân: xem `QA_REPORT.md`; một số chưa xác định.
- Đồng bộ (`scripts/check_sync.py`): thường 60 phút (143 câu), MP4 nhanh 60 phút (143 câu) và 120 phút (287 câu) đều không mất câu, lệch 0,1-0,2 ms. Lần đo đầu báo −300 ms do cửa sổ dò bắt trúng câu liền trước; đã thu hẹp cửa sổ và đo lại.
- Giao diện (`scripts/check_ui.py`, xuất 10 phút có mã hoá lại hình): nhịp 50 ms, trung vị 50 ms, p99 56 ms, chậm nhất 275 ms (lượt đầu) và 68 ms (lượt sau).
- Hủy sau 20 giây: dừng trong 0,13 s, không còn FFmpeg, thư mục xuất trống. Chạy lại: hoàn tất, đúng 600 s.

## 8. Giới hạn còn lại

- Chưa chạy trên Windows, gồm cả máy i5-4210U/8 GB.
- Chưa thử model và API thật; chưa đánh giá bằng tai chất lượng giọng.
- Video thử là tổng hợp: chưa thử tốc độ khung biến đổi, nhiều track âm thanh hoặc file hỏng một phần ở độ dài lớn.
- GitHub Actions chưa chạy. Bộ cài và gói cập nhật chưa chạy thật.
- Cảnh báo phụ thuộc: `pillow`, `sentencepiece`.

## 9. Đề xuất tiếp theo

1. Trên máy Windows: sao lưu, cài thử gói cập nhật, chạy một phim thật qua OCR → dịch → VieNeu → MP4, nghe vài đoạn và thử Hủy/Tiếp tục.
2. Push nhánh, chạy CI, mở PR. Không merge khi CI chưa đạt.
3. Tăng số phiên bản trước khi phát hành.
4. Đo thời gian OCR, dịch, TTS với model thật rồi mới tối ưu tiếp.
5. Thử nâng `sentencepiece` 0.2.1 cùng test NMT thật; dọn các test cũ lỗi thời hoặc treo ở hộp thoại.
