# Video Dubber Pro 2.2.27
## Auto Process

- Dùng trực tiếp chế độ OCR trong Cài đặt, kể cả Việt • Đa khung. Không tự chuyển sang Việt tự động.
- Cấu hình đồng bộ với Đọc chữ: tần suất, tin cậy, bỏ đầu/cuối, vùng OCR, gộp câu, lọc rác và lựa chọn dịch. Hiển thị tóm tắt trước khi chạy.
- Dùng các bước thanh lọc/AI, bộ đọc, thông số trộn âm, kiểu MP4 và lựa chọn tải Drive hiện tại; model không có sẽ báo rõ thay vì đổi ngầm.
- Tiếp tục lượt cũ dùng thông số đã lưu; đường dẫn đích và kết nối Drive có thể khác theo máy. Lượt quét trước 2.2.27 giữ khóa đệm cũ.

## Đọc sách

1. Mở tab Đọc sách. Không cần video. Dán văn bản hoặc nhập TXT UTF-8/UTF-16 BOM.
2. Bấm Process Transcript; mỗi đoạn có tối đa 15 chữ (đếm đơn vị ngăn cách bằng khoảng trắng), ưu tiên ngắt tại dấu câu. Có thể sửa đoạn trong bảng; đoạn trên 15 chữ phải sửa trước khi tổng hợp.
3. Chọn bộ đọc, giọng Việt, tốc độ, khoảng nghỉ, MP3 hoặc WAV. Có thể sao chép thông số từ Giọng AI; việc chọn giọng tại Đọc sách không đổi cấu hình phim. VieNeu-TTS/Piper dùng điều phối tài nguyên cục bộ hiện có; các dịch vụ online cần sự đồng ý.
4. Bấm Tạo giọng AI và xuất. Tạm dừng trên thanh tiến độ. Sau khi dừng, bấm Tiếp tục tại tab Đọc sách. Lỗi giữ lại những WAV đã ghi thành công. Đổi giọng/tốc độ không xóa đệm cũ.
5. Chỉ ghép / xuất lại cho phép tạo định dạng khác từ đệm đầy đủ, không gọi lại TTS.
6. Mở thư mục Output hoặc nghe bản xuất.

Mỗi sách được lưu trong `%LOCALAPPDATA%\VietDubPro\Studio21\Books\project-<tên>`:
`book.json` (nguồn và thiết lập), `source.txt`, `transcript.json`, `Voices`, `Runs`, `Output`. Không ghi khóa API. Chép cả thư mục sang máy khác khi đã dừng và đóng app; dùng Mở thư mục dự án ở tab Đọc sách. Bộ đọc và model tương ứng phải được cài trên máy mới. Ghép âm thanh từng đoạn để tránh nạp toàn bộ sách vào RAM. Tệp xuất có tên riêng, không ghi đè bản cũ. Đệm sách được giữ để đọc lại/đổi định dạng và không bị dọn khi hoàn tất phim.

## Cài đặt

Đóng app và chạy Update 2.2.27 trên bản cài hiện có (2.2.6–2.2.26). Không cần cài Full Setup lại. Không tạo Full Setup mới hoặc push GitHub cho lần cập nhật thường này.

13 bài kiểm thử riêng cho Đọc sách, Auto Process, UI và hợp đồng dịch đã qua trên Linux với Qt offscreen; FFmpeg ghép MP3/WAV thật, âm thanh TTS giả lập. Các bài hồi quy MP4, dự án, bộ nhớ đệm cũng đã chạy. Không có trọng số giọng thực tế của Windows. Cần thử cài và đọc mẫu thực trên Windows 10/11.
