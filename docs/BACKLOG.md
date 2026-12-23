# Backlog tối ưu (Phase 7)

Mức: **Nghiêm trọng** = app không chạy hoặc mất dữ liệu; **Cao** = sản phẩm lồng tiếng sai mà không báo; **Trung bình** = chậm, khó dùng, rủi ro có điều kiện; **Thấp** = dọn dẹp.
Trạng thái "Đã sửa" nghĩa là đã có trong nhánh này và có test chạy trên Linux. Chưa mục nào được thử trên Windows.

Không mở lại được tài liệu audit đợt đầu, nên danh sách được dựng lại từ mã nguồn và kết quả Phase 2-6. Đợt rà Phase 7 (ghi đè file khi xuất, xoá file, tải model, `shell`/`eval`/`pickle`) không tìm thấy lỗi nghiêm trọng mới trong mã gốc. Đây là rà soát có chọn lọc, không phải kiểm toán bảo mật đầy đủ.

| ID | Mức | Vấn đề | Trạng thái |
|---|---|---|---|
| B01 | Nghiêm trọng | Script cập nhật không chép `core/pool.py`, `core/health.py` (lỗi do thay đổi Phase 2/4 của nhánh này) | Đã sửa |
| B02 | Cao | Tạo lại giọng nhưng video vẫn dùng bản `.fit.wav` cũ | Đã sửa |
| B03 | Cao | Giọng im lặng được coi là thành công và lưu cache | Đã sửa |
| B04 | Trung bình | Chế độ Low Memory không giới hạn số tiến trình FFmpeg mới | Đã sửa |
| B05 | Trung bình | Cài MDX dở dang để lại file hỏng; ghi file lỗi để lại file tạm | Đã sửa |
| B06 | Trung bình | Thiếu thành phần cài đặt mà không báo; chọn lại thư mục nhiều lần | Đã sửa |
| B07 | Trung bình | `sentencepiece 0.2.0` có cảnh báo PYSEC-2026-1909 (sửa ở 0.2.1) | Đã nâng lên 0.2.1 ở 3.1.10; máy đã cài chỉ nhận khi dùng bộ cài đầy đủ mới |
| B08 | Trung bình | `pillow 13.0.0` có CVE-2026-137940 | Chưa có bản sửa; app không dùng ImageMath, có test canh |
| B09 | Trung bình | Chưa chạy trên Windows, chưa thử model VieNeu/PP-OCRv5 thật, GitHub Actions chưa chạy | Cần máy Windows của Nam |
| B10 | Trung bình | 44 file test cũ lỗi hoặc treo khi thiếu model; một số test đã lỗi thời hoặc treo ở hộp thoại | Chờ: xem `QA_REPORT.md` |
| B11 | Trung bình | Lọc thoại báo `FileNotFoundError` khi thiếu `models/viet_rank.json` | Chờ: chỉ xảy ra khi bản cài thiếu model |
| B12 | Thấp | `packaging/build_windows.bat` → Inno Setup còn ghi 2.2.0 | Đề xuất ngừng dùng, chưa xoá |
| B13 | Thấp | Bản cập nhật tiếp theo nên tăng số phiên bản thay vì dựng lại 3.1.8 | Quyết định khi phát hành |

## Thay đổi chất lượng âm thanh/hình (cần duyệt vì đổi kết quả hiện tại)

Chuẩn hoá loudness mặc định, bảng thuật ngữ, làm chậm câu ngắn, `+faststart` cho MP4 nhanh, mã hoá NVENC/QSV, xoá file trung gian.
