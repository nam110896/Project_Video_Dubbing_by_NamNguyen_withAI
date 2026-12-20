# Video Dubber Pro 2.2.26

- Xuất MP4 nhanh có thanh trượt và ô nhập âm gốc (0–100%, mặc định 50%). Giọng Việt vẫn 100%.
- Tab Xuất và Cài đặt đồng bộ tức thì. Chọn Nhanh hoặc Bình thường, Lưu cho phim hiện tại hoặc Đặt làm mặc định cho phim mới. Auto Process và PROCESS TO MP4 dùng cùng thiết lập. Bình thường giữ các mức Trộn âm riêng.
- Mốc dừng lưu mức âm lượng của lượt xử lý. Khi mở dự án hoặc Tiếp tục, mức được phục hồi. Dự án cũ thiếu thiết lập này sẽ dùng 50%.
- Giữ checkpoint AAC cũ ở 50%; các mức khác tạo checkpoint riêng. Chọn lại mức đã dùng có thể tiếp tục từ cache. 0% bỏ giải mã âm gốc.
- Chỉ dựng lại Full Setup khi yêu cầu phát hành/push. Bản Update dành cho máy đã cài app 2.2.6–2.2.25.

Kiểm thử: 33 bài regression pass trong Linux/Qt (bao gồm MP4, mức âm lượng, cache, phiên làm việc, dự án và timing). Chưa smoke-test trên Windows.
