# Video Dubber Pro 2.2.15

Cài bản cập nhật sau khi đóng ứng dụng 2.2.6 đến 2.2.14. Giữ nguyên dữ liệu ứng dụng. Mã nguồn không kèm runtime Windows và các mô hình.

## Tạm dừng và tiếp tục
Bấm Tạm dừng và chờ nút Tiếp tục hiện ra. Mở lại đúng tệp video tại đường dẫn cũ, không thay nội dung. Chọn lượt cần tiếp tục ở cạnh thanh tiến độ. Dùng Xem chi tiết để đọc thông báo lỗi trong phiên. Các khóa dịch vụ phải nhập lại sau khi thoát. Lượt dở được lưu trong Studio21/Films hoặc Draft cho tác vụ chưa có phim. Lượt đang dở có thể chiếm dung lượng đến khi hoàn tất hay Hủy.

## Đổi giọng
Tạm dừng Adam. Chọn Edge TTS và vi-VN-NamMinhNeural rồi bấm Tạo giọng AI để bắt đầu lượt riêng. Chọn lại VieNeu-TTS và Adam, chọn đúng lượt theo tên và giờ nếu có nhiều lượt, rồi bấm Tiếp tục. Kiểm tra số câu còn dùng được trước khi xác nhận. Nếu phụ đề đã đổi, app hỏi trước khi khôi phục bảng cũ. Hủy có xác nhận, chỉ bỏ mốc của lượt đã chọn. Các WAV dùng chung, đầu vào và bản xuất vẫn được giữ.

## Phạm vi
OCR lưu từng đợt và khi dừng có kiểm soát. Duyệt AI và dịch tận dụng các nhóm đã lưu. Giọng đọc dùng lại từng WAV theo lời thoại và cấu hình. Auto Process chuyển sang lượt tạo giọng khi duyệt xong. Tạo MP4 với libx264 trên phim tốc độ khung hình cố định tương thích dài hơn 120 giây có thể dùng lại đoạn hình đã mã hóa đủ khung. Các bước trộn âm, ghép, sao chép Drive và mã hóa không tương thích có thể chạy lại bước hiện tại. Tác vụ phụ như thử giọng và kiểm tra kết nối có thể thử lại trong phiên. Không có cơ chế phục hồi tệp bị xóa ngoài ứng dụng.

Kiểm thử trong tests/test_process15.py, tests/test_resume13.py và tests/test_feedback14.py. Đóng gói với NSIS và packaging/Update_2.2.15.nsi.
