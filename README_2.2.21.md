# Video Dubber Pro 2.2.21

Sửa lỗi LP_Counters khi nhiều luồng cùng đọc RAM Windows. Các luồng dùng chung kiểu dữ liệu, mỗi lần đọc dùng bộ đệm riêng. Nếu Windows không trả về RAM của app, Property hiển thị dấu gạch ngang và vẫn dùng RAM hệ thống nếu đọc được.

Lưu dự án hoặc tạm dừng rồi đóng app. Cài trên bản 2.2.6–2.2.20. Mở lại dự án và chọn Tiếp tục nếu có mốc đã lưu. Bản vá không xóa WAV, thay đổi cấu hình giọng hay định dạng dự án.

Kiểm thử mô phỏng trên Linux gồm 800 lần đọc từ 8 luồng. Bài thử API Windows thật trong tests/test_memory21.py cần chạy trên Windows. Mã nguồn không kèm mô hình và runtime lớn.
