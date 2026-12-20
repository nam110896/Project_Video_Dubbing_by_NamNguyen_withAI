# Video Dubber Pro 2.2.19 — So sánh cấu hình hiệu suất

Cài bản cập nhật trên app nền đã cài (2.2.6–2.2.18), sau khi lưu dự án và đóng app.

- Trong Property, chọn chế độ hiệu suất và bấm Áp dụng. Bảng ghi tám thông số trước và sau: chế độ lưu, chế độ thực thi, trần worker local, worker dự kiến, luồng ONNX mỗi worker VieNeu, RAM dự phòng mục tiêu, luồng OCR ONNX và giới hạn nhóm dịch NMT.
- Hai cột dùng cùng số liệu CPU và RAM tại thời điểm bấm Áp dụng. Các thay đổi được tô màu. Nếu cấu hình không đổi, bảng báo 0 thông số thay đổi. Bảng ghi lần áp dụng gần nhất, tự lưu cùng cấu hình riêng của máy; không theo project. Xuất báo cáo TXT có trường last_performance_comparison.
- Ô Tối đa chỉ hiển thị khi chọn Custom. Lựa chọn chưa lưu được ghi rõ trên giao diện.
- Khôi phục Auto lập một bảng so sánh mới như Áp dụng. Quá trình đang chạy không cho thay đổi cấu hình.
- Thông tin dự kiến cho lượt mới cập nhật theo RAM hiện tại, tách riêng với bảng đã lưu và pool TTS đang hoạt động. Khi chờ RAM hoặc kết thúc TTS, không báo nhầm pool đang chạy. Số luồng ONNX được cấu hình cho VieNeu, không phải số luồng đo được của Piper.
- RAM dự phòng là mục tiêu, không được đặt trước. Các thông số dự kiến không phải số liệu benchmark tốc độ. Không thay đổi giọng, số bước Nano, tốc độ đọc, project hoặc WAV đã tạo.

Đã kiểm tra 14 tình huống trên Linux, gồm GUI offscreen, so sánh cùng mẫu RAM, dữ liệu cũ, lỗi ghi, cấu hình từng máy và tiếp tục project. Chưa chạy bộ cài trên Windows. Bản mã nguồn không kèm runtime và trọng số mô hình lớn.
