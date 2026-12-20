# Video Dubber Pro 2.2.16 • Chuyển dự án giữa hai máy

Cập nhật trên Windows từ bản 2.2.6–2.2.15. Cài ứng dụng và các mô hình cần dùng trên cả hai máy. Mã nguồn không kèm runtime và mô hình. Khóa API và đăng nhập dịch vụ cần thiết lập riêng.

## Máy A
1. Mở video hoặc đúng phim đang làm. Nếu đang chạy, bấm Tạm dừng và chờ app lưu xong.
2. Bấm Tạo thư mục dự án. Chọn thư mục cha và đặt tên mới, chẳng hạn project-phimA. Dự trù dung lượng cho bản sao video, giọng và bản xuất.
3. App chuyển sang bản trong thư mục mới và tự lưu từ đây. Khi chuyển máy, tạm dừng, chờ Tiếp tục hiện ra và đóng app. Chép nguyên thư mục, kể cả thư mục con. Giữ bản trên máy A cho đến khi kiểm tra xong ở máy B.

## Máy B
1. Chờ sao chép hoặc đồng bộ hoàn tất. Chỉ mở dự án tin cậy. Có thể đổi tên thư mục ngoài cùng, giữ cấu trúc bên trong.
2. Bấm Mở thư mục dự án, chọn project-phimA. App kiểm tra nội dung video rồi nạp bảng, cài đặt và danh sách đang dở.
3. Chọn lượt rồi bấm Tiếp tục. Nếu đã xuất nhiều giọng, kiểm tra đúng giọng trước khi xác nhận. Muốn đổi cấu hình, chọn thông số mới và chạy lượt mới. Các lượt đang dở khác vẫn được giữ. Hủy xóa mốc của lượt đã chọn.
4. Mỗi lần chỉ làm việc trên một máy. Không sửa video gốc trong thư mục. Mở video ngoài thư mục sẽ dùng chế độ lưu cục bộ cũ.

## Dữ liệu
- VideoDubber.project.json nhận diện dự án và kiểm tra video.
- Media chứa video và các tệp đầu vào bổ sung.
- State chứa bảng phụ đề, cấu hình, lịch sử, dữ liệu dịch và mốc từng lượt. State/Scans giữ kết quả quét đã xong.
- Voices chứa những câu đọc đã lưu theo giọng và cấu hình.
- Output chứa bản đọc MP3, thời gian, bản xuất MP4 và phụ đề đi kèm.

Khi chuyển từ bản cũ, app thu thập dữ liệu còn tồn tại của phim, tệp WAV tham chiếu bởi lượt đang dở hay bảng và giọng hiện tại, cùng bản xuất nhận diện được trong thư mục mang tên phim. Các bản xuất độc lập và tệp đã xóa không tự phục hồi.

OCR tiếp tục tại mẫu đã lưu, có thể đọc lại khung hình liền trước. Các nhóm dịch, câu đọc và đoạn hình H.264 tương thích có thể được dùng lại. Bước chưa hoàn tất như trộn âm hoặc ghép cuối có thể cần chạy lại. Tốc độ khung hình biến đổi, mã hóa GPU hoặc sao chép trực tiếp có thể cần xuất lại cả bước. Khác định dạng đầu ra không bắt buộc quét lại phim.

Kiểm thử chuyển dự án trong tests/test_portable16.py. Đóng gói với NSIS và packaging/Update_2.2.16.nsi.
