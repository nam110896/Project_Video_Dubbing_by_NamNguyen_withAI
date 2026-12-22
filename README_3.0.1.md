# Video Dubber Pro 3.0.1 • Chọn tác vụ cho từng dự án

Tạm dừng tác vụ đang chạy, đợi lưu tiến độ rồi đóng ứng dụng trước khi chạy VietnameseSubtitleAIDubberPro_Update_3.0.1.exe trên bản 3.0.0 đã cài. Đây là gói cập nhật, cần bộ cài nền có sẵn.

## Xếp hàng

Mở video hoặc thư mục dự án. Chọn tác vụ ở thanh trên cùng và xem mô tả bên dưới. Nhấn **Add to Queue** để đưa vào hàng đợi. Thêm các dự án khác rồi chạy hàng đợi từ Dashboard. **Run now** chạy ngay khi máy đang rảnh. Để sửa một lượt chờ, chọn **Edit** rồi **Save to Queue**.

| Lựa chọn | Kết quả |
| --- | --- |
| Auto Process | Đọc chữ → tạo transcript → AI kiểm tra → tạo giọng AI → xuất MP4. |
| OCR → TXT | Quét video và lưu tệp tên_phim_transcript.txt trong dự án. |
| OCR → TXT → AI | Quét video và lưu transcript đã được AI kiểm tra. Dừng trước bước tạo giọng. |
| Voice → MP3 | Dùng bảng thoại trong Biên tập và giọng ở Giọng AI để tạo MP3 đã căn theo video. Có thể nhập TXT/SRT trước. |
| Voice → MP4 | Chọn bản đã tạo trong danh sách hoặc bấm Chọn MP3 để ghép bản giọng sẵn có với video. |

Hai lựa chọn có AI cần mô hình kiểm tra đã cài. Chúng bật kiểm tra cho lượt đó và giữ nguyên cài đặt chung. Với nguồn ngoại ngữ, ứng dụng dịch sang tiếng Việt trước khi rà soát. Nút Chạy theo Cài đặt trong Đọc chữ vẫn chạy theo các bước tùy chọn riêng.

## Dùng MP3 bên ngoài

Nếu thiếu tệp .timing.json hoặc bảng thoại không khớp, hãy xác nhận ghép nhanh chỉ khi MP3 đã căn đúng vị trí. Chênh lệch thời lượng tối đa 0,3 giây. Cách này dùng âm gốc theo phần trăm ở tab Xuất và MP3 ở mức 100%, không xuất transcript kèm phim. Nếu MP3 đã đổi kích thước, thời gian sửa hoặc bị di chuyển trước khi chạy, dùng Edit để chọn lại.

Các lượt xếp từ 3.0.0 giữ quy trình cũ. Chọn Resume trên Dashboard để tiếp tục lượt đã tạm dừng. Chỉ lưu lại qua Edit khi muốn thay cấu hình và chạy lại lượt đó.
