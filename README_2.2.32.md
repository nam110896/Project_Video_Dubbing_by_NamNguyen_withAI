# Video Dubber Pro 2.2.32

## Ghép bản MP3 đã căn sẵn khi bảng thoại thay đổi

Lưu công việc và đóng ứng dụng. Chạy VietnameseSubtitleAIDubberPro_Update_2.2.32.exe trên máy đã cài bản 2.2.6 đến 2.2.31 ở vị trí mặc định. Sau khi mở lại, kiểm tra số phiên bản 2.2.32.

1. Mở đúng dự án và chọn lượt Xuất MP4 đang dở. Bấm **Tiếp tục**. Với lượt mới, chọn MP3 đã căn theo phim trong tab **Xuất**, chọn **Nhanh**, đặt mức âm gốc và bấm **Xuất MP4**.
2. Khi thông tin thời gian của MP3 không khớp bảng, app sẽ hỏi trước khi ghép. Kiểm tra tên bản đọc và mức âm gốc. Chọn **Có** để ghép trực tiếp hoặc **Không** để quay lại. Nếu tạm dừng, app sẽ hỏi lại khi tiếp tục để tránh dùng nhầm bản đọc.
3. App kiểm tra thời lượng MP3 so với phim, giới hạn sai lệch 0,3 giây. Nếu hợp lệ, app dùng MP3 ở 100% và trộn âm gốc theo mức đã chọn. App không tạo giọng lại, không chỉnh thời gian từng câu, không thay bảng thoại, không xuất transcript đi kèm và không tự dọn đệm của phiên này.
4. Kiểm tra đầu, giữa và cuối phim trước khi dọn bộ nhớ. Cùng thời lượng không đảm bảo cùng bản dựng. Nếu cần đọc đúng mọi chỉnh sửa trong bảng mới, hãy tạo bản đọc mới.

Chế độ Bình thường và các bản đọc khớp vẫn dùng quy trình kiểm tra cũ. Hãy giữ tệp .timing.json cạnh MP3.

## Kiểm thử

Hai ca mới trong tests/test_release32.py kiểm tra bảng 4.759 dòng so với 5.499 đoạn, từ chối sai thời lượng, từ chối hoặc chấp thuận ghép và tiếp tục xuất trên video ngắn bằng FFmpeg. Kiểm tra bổ sung trong tests/test_quick26.py và tests/test_tracks30.py. Môi trường Linux với Qt offscreen. Chưa chạy bộ cài trên Windows.
