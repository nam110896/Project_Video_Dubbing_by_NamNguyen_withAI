# Video Dubber Pro 2.2.8

Lưu dự án, đóng ứng dụng 2.2.6 hoặc 2.2.7 rồi nhấp đúp bản cập nhật. Trình cài đặt sao lưu mã thay đổi trong backup_before_2.2.8. Gói này cần bản cũ đã cài theo đường dẫn mặc định. Không cần cài 2.2.7 trước.

## Lưu và đổi người đọc

1. Mở phim và kiểm tra lời thoại. Trong Xuất, đặt thư mục và tên phim.
2. Chọn giọng trong Giọng AI, bấm Tạo toàn bộ hoặc Tạo giọng AI ở Biên tập. Thanh trạng thái hiện tên giọng. Bản MP3 chỉ có lời đọc, giữ các khoảng lặng khớp với phim. Nghe thử từng câu sẽ không tạo MP3 toàn phim.
3. Với phim A và giọng Nam Minh, app lưu Phim A/Phim A_NamMinh.mp3. Nhiều vai khác giọng cùng xuất hiện trong tên. Giữ tệp .timing.json bên cạnh để kiểm tra câu và mốc thời gian. Tạo lại cùng tên sẽ thêm số.
4. Đổi người đọc và bấm tạo lần nữa để có thêm lựa chọn. Tab Xuất chọn sẵn bản vừa tạo. Đổi trong danh sách, hoặc bấm Chọn MP3. Nghe thử ở Trộn âm và bấm Xuất MP4. Phim đã có MP4 sẽ được xuất vào thư mục đánh số mới. Các bản đọc cũ vẫn ở thư mục tên phim ban đầu.
5. Khi thay đổi lời thoại, vai hoặc khung giờ, hãy tạo lại bản đọc. Với MP3 ngoài không có tệp dữ liệu, app chỉ đối chiếu thời lượng. Hãy tự kiểm tra khớp lời. Nếu chỉ có bộ nhớ đệm từ bản trước, chọn đúng giọng và tốc độ cũ rồi bấm tạo toàn bộ một lần để lưu MP3.

## Chạy tự động

Auto Process, Tạo thẳng MP4 và PROCESS TO MP4 tạo giọng theo thiết lập hiện hành và lưu thêm tệp _thong_tin.txt khi xuất MP4. Muốn dùng một MP3 đã lưu, hãy bấm Xuất MP4 thủ công. Bản xuất thủ công vẫn kèm transcript. Tần suất quét và FPS video được ghi riêng. Khi dùng bảng Biên tập có sẵn, báo cáo ghi rõ các thiết lập tham khảo nếu lần xuất không chạy lại OCR hoặc dịch.

## Qwen Việt → Việt

Trong Cài đặt, bật Qwen • Việt → Việt và lưu. Mặc định tắt vì cần thêm một lượt xử lý. Áp dụng khi duyệt AI cục bộ, Auto Process sau bước dịch hoặc làm sạch, và quét chuyên sâu tiếng Việt. Có thể chạy riêng ở Biên tập bằng Dịch sang Việt, nguồn Việt, chọn Qwen. Cần Qwen3 tích hợp hoặc Ollama với Qwen3 phù hợp đã cài. Kiểm tra lại tên riêng và nghĩa trước khi lồng tiếng.
