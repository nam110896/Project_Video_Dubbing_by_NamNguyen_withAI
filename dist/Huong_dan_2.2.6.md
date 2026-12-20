# Video Dubber Pro 2.2.6

Lưu dự án, đóng ứng dụng rồi chạy bản Update trên Windows 64-bit đã cài bản 2.2.0 đến 2.2.5 ở vị trí mặc định. Gói này bao gồm các thay đổi trước và năm mô hình NMT. Không cần cài lần lượt các bản trung gian.

## Chỉnh số luồng
Trong Giọng AI hoặc Cài đặt, chọn bộ đọc, nhập số nguyên 1–10 vào ô Số luồng tối đa. Bấm Lưu để giữ cấu hình phim hiện tại hoặc Đặt làm mặc định để áp dụng cho phim mới. Đổi bộ đọc sẽ hiện giá trị riêng của bộ đó. Tab Thử giọng cũng dùng thiết lập này khi đọc tệp SRT/TXT thành WAV.

Mặc định Edge TTS 3, VieNeu-TTS 5 (giữ lựa chọn cũ nếu đã lưu), Piper, Local API, Azure và Google TTS mỗi bộ 1. Mức này điều khiển số câu đang tạo đồng thời. Tốc độ phát âm vẫn điều chỉnh ở ô Tốc độ. Khi chỉ thử một câu, app chỉ tạo một câu.

Chọn 2–3 trước khi tăng dần. Với VieNeu và Piper, app có thể giảm theo CPU và RAM. Mỗi luồng cục bộ có thể cần một bản mô hình riêng. Hạ số luồng nếu máy chậm hoặc thiếu RAM. Local API phụ thuộc khả năng xử lý đồng thời của máy chủ do bạn cài. Khi Edge TTS phải thử lại, app có thể giảm số luồng của lượt chạy. Nếu bị từ chối hoặc giới hạn yêu cầu, app ngừng gửi câu mới và giữ kết quả đã lưu. Azure và Google TTS vẫn yêu cầu xác nhận phí. Những yêu cầu đã gửi có thể bị tính phí kể cả khi hủy.

Mỗi câu có tệp âm thanh riêng, câu trùng cùng cấu hình dùng lại cache. Thay số luồng không đổi khóa cache. Bấm Tạo toàn bộ để tiếp tục sau khi dừng. Các tác vụ đã gửi có thể cần thời gian để kết thúc. Không xuất MP4 khi còn thiếu âm thanh.

## Xác minh
19 bài pytest đạt, gồm kiểm tra nhập và khôi phục thiết lập, đường dẫn cache ở cả sáu bộ đọc, tạo âm thanh thực với Piper và VieNeu và một số kiểm thử lỗi có mô phỏng. Đã thử Nam Minh 3 luồng trên 3 câu thật. Chưa kiểm thử tải 10 luồng kéo dài, Windows trực tiếp, tài khoản trả phí hoặc máy chủ Local API của bạn.

ZIP mã nguồn chứa mã Python, kiểm thử và script đóng gói. Các mô hình và thư viện nhị phân lớn nằm trong bộ cài và bản nguồn nền 2.2.3, không kèm trong ZIP.
