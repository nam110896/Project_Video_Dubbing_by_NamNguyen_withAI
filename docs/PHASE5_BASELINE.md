# Phase 5 — Mốc so sánh và bảo toàn chức năng

Nền: `536782d` (3.1.8, origin/main). Nhánh làm việc: `phase5/feature-preservation` (tách từ `audit/fit-cache`, chưa commit).

Lưu ý thứ tự: các thay đổi Phase 2–4 được làm trước khi có nhánh và tài liệu này. Mốc so sánh được dựng lại từ một bản sao sạch của nền, không phải chụp trước khi sửa.

## Hành vi nền

- `tests/baseline_surface.json`: tab, nút, ô chọn và chế độ hàng đợi chụp từ 3.1.8. `tests/test_baseline_ui.py` báo lỗi nếu mất hoặc đổi tên mục nào; thêm mới thì được.
- So từng tệp test giữa nền và nhánh, cùng điều kiện (model và Piper giả, hồ sơ tạm): các lỗi giống nhau, trừ `test_modes301`. Trên nền tệp này treo ở hộp thoại; trên nhánh test đã được sửa để qua hộp thoại, còn lại 2 lỗi `test_mux` do danh sách chế độ mong đợi đã cũ.

## Chức năng biến mất trong lịch sử (17 commit)

| Phiên bản | Mục | Kết luận |
|---|---|---|
| 2.2.32 | Tab Drive Connection | Gỡ theo yêu cầu chủ dự án (REGRESSION_REPORT), FEAT-031 |
| 2.2.32 | "Mở thư mục Output" ở Đọc sách | Đổi thành "Mở nơi lưu sách" |
| 3.0.2 | Thay tất cả, Đặt làm mặc định, Quét phụ đề, gộp câu trùng | Đổi thành "Thay tất cả đã tích", "Lưu mặc định", "Quét phụ đề + Thanh lọc", ô "Phát hiện câu trùng" |
| 3.1.4 | Nhập SRT, Dịch sang Việt, Dịch toàn bộ, Câu mẫu | Đổi thành "Nhập Transcript", "Dịch thuật", phạm vi trong hộp thoại, hai nút mẫu Việt/Anh |
| 3.1.4 | Cài giọng Anh ở Đọc sách | Chuyển sang Thử giọng |
| 3.1.4 | Nút mở Translation Lab và "Hướng dẫn Google" trong hộp thoại dịch | Google Web miễn phí nằm trong danh sách dịch vụ; Lab mở từ tab/công cụ. **Không thấy nút thay thế cho liên kết hướng dẫn** |
| 3.1.4 | Báo lỗi khi thiếu Inst HQ 3 (`check_mix`) | Đổi thành chạy tiếp kèm thông báo dùng cách trộn thay thế |
| 3.1.7 | Lọc link riêng, cập nhật lời không ID, MP4 nâng cao, dò model | FEATURE_INVENTORY ghi là người dùng yêu cầu bỏ |

Phạm vi quét: tên hàm/lớp và nhãn điều khiển trong mã Python. Thay đổi hành vi bên trong hàm cùng tên có thể không lộ ra.

## Lỗi test trên nền (không do nhánh này)

- Thiếu model hoặc bộ chạy thật (PP-OCRv5, VieNeu, Piper, Qwen, NMT): phần lớn lỗi.
- Test cũ so với mã: `test_ui25::test_clean_ui` (còn đòi tab Drive), `test_noise::test_roi_guard`, `test_v200::test_controls`, `test_modes301::test_mux`, `test_translate::test_ui`.
- Treo ở hộp thoại: một test trong mỗi tệp `test_steps22`, `test_earliest`, `test_release30`.
- Chưa phân định, nhiều khả năng phụ thuộc `viet_rank.json` (ở đây là tệp giả): `test_smart12`, `test_review`, `test_finishing`, `test_context`, `test_release28`, `test_22::test_settings`, `test_review_speed::test_quick`, `test_update::test_preview`.

## Module bị tác động bởi Phase 2–4

`core/`: audio_sync, audio_mixer, quick24, video_exporter, subtitle_manager, queue30, reader28, feedback14, pool (mới), health (mới). `tts/`: tts_cache, voice_manager, local18, edge_pool, multi. `app/`: main_window, dashboard30, runner30, export_tab, workspace, appearance28, audio_mixer_tab.

## Rủi ro tương thích

| Thay đổi hành vi | Rủi ro | Cách giảm / quay lui |
|---|---|---|
| Giọng toàn số 0 cho câu có chữ bị coi là lỗi | Lượt trước đây "xong" nay dừng báo lỗi | Kiểm câu được báo; bỏ kiểm tra trong `tts_cache.spoken` |
| Khóa đệm căn giọng gồm nội dung âm thanh | Lần xuất đầu sau cập nhật căn lại giọng (không tạo lại giọng) | Đệm cũ không bị xóa |
| Chạy nhiều FFmpeg song song | Tốn thêm RAM | Low Memory tự giới hạn 2 |
| Thư mục xuất được nhớ sang dự án mới | Khác thói quen cũ | Hồ sơ đã lưu vẫn ưu tiên |
| `gain.wav` mono | Công cụ ngoài đọc tệp trung gian này sẽ thấy 1 kênh | Đầu ra cuối không đổi trong phép đo Phase 3 |
| Hai module mới | Bản cập nhật nhỏ thiếu module sẽ không mở được app | Bắt buộc đóng gói `core/pool.py`, `core/health.py` và thử trên máy Windows |
| Sửa hai test cũ (`test_modes301`, `test_quick24`) | Nới điều kiện kiểm tra | Xem diff khi duyệt |

## Đề xuất (chưa làm, cần duyệt)

- Đánh dấu DEPRECATED rồi mới xét xóa `core/drive229.py`, `core/link28.py` (đã không còn trên giao diện).
- `packaging/build_windows.bat` còn dựng bản Inno ghi 2.2.0: đề xuất ghi chú ngưng dùng, không xóa.
- Cập nhật các test cũ ở trên trong một thay đổi riêng.

## Chưa chạy

Windows 10, model thật, dịch vụ trả phí, dựng và cài bộ cài đặt, bấm thử giao diện trên màn hình thật.
