# Kiểm thử Video Dubber Pro 2.2.31

## Kết quả

118 ca riêng biệt đạt trong các nhóm kiểm tra trọng tâm sau khi chạy lại các ca bị ảnh hưởng. Một ca Piper Việt và Anh thực bị bỏ qua vì thiếu mô hình tiếng Anh. Kết quả được tổng hợp từ nhiều lượt chạy, tính một lần cho mỗi ca. Lượt chạy rộng ban đầu khi thiếu mô hình đã hết thời gian và chưa hoàn tất toàn bộ kho kiểm thử. Các ca liên quan được chạy lại sau khi bổ sung tài nguyên từ bộ cài 2.2.30 và tách thư mục kiểm thử.

Môi trường Linux, Python 3.12.16, Qt 6.8.3 ở chế độ không hiển thị, FFmpeg và FFprobe. Chưa chạy trình cài trên Windows 10 hay 11, chưa đo máy A hoặc máy B. Chưa kiểm tra dịch vụ trả phí, sự cố RAM thật trên Windows hay suy luận Qwen3 4B thật.

| Hạng mục | Kết quả kiểm tra |
| --- | --- |
| Dự án sách | Nhập TXT, gõ tay, lưu thư mục, khôi phục văn bản, mở lại sau tạm dừng, sao chép dự án dở và xuất MP3 |
| Bảng đọc | Gộp 15 chữ, từ chối 16 chữ và dòng không liên tiếp, xóa nhiều dòng, hoàn tác, xem và sửa đề xuất lọc |
| Giọng đọc | Tạo giọng VieNeu và Piper Việt thực. Khi thiếu Piper Anh, thử đường tiếp tục với 7 dòng đã có bằng bộ đọc mô phỏng |
| Qwen3 | Giả lập ba lần ngắt liên tiếp ở dòng 51. Chia nhóm 50, 25, 10 và 5. Đủ 103 dòng theo thứ tự. Kiểm tra đếm ngược bằng đồng hồ mô phỏng, giới hạn và hủy |
| Windows Property | Mô phỏng ngoại lệ LP_Counters. Bỏ qua chỉ số không đọc được |
| Inst HQ 3 | Mô phỏng thiếu mô hình và kiểm tra cả bốn lựa chọn |
| MP3 và MP4 | Kiểm tra câu, vai, dạng Unicode, khoảng trắng, dung sai 2 ms, mốc gốc và mốc đã căn. Thử Auto Process, xuất video, dừng và mở lại |
| Dọn dẹp | Giữ đầu vào, bảo vệ lượt đang dở, bỏ qua tệp lạ và kiểm tra lại danh tính tệp trước khi xóa |

Một nhóm riêng gồm 24 ca về giọng đọc, Property, track và MP4 nhanh đã đạt, trong đó có xuất thủ công và tự động với mức 0%, 30%, 50%, 100%. Nhóm này có ca trùng với nhóm trọng tâm nên không cộng vào số trên.

## Năm mẫu TXT đã thử

| Mẫu | Đoạn | Đoạn EN | Ghi nhận khi lọc | Số chữ tối đa |
| --- | ---: | ---: | ---: | ---: |
| text1.txt | 29 | 1 | 23 | 15 |
| text2.txt | 232 | 48 | 58 | 15 |
| text3.txt | 51 | 19 | 5 | 15 |
| text4.txt | 95 | 0 | 41 | 15 |
| text5.txt | 53 | 0 | 33 | 15 |

Đây là số liệu phân đoạn tự động. Một dòng có thể có nhiều thay đổi. Chưa đánh giá chất lượng phát âm bằng cách nghe toàn bộ 460 đoạn.

## Gói cập nhật

Đã tạo bằng NSIS, giải nén và đối chiếu từng byte của 64 tệp Python với mã nguồn. Hai mô-đun Drive cũ được gỡ khỏi thư mục chạy. Tệp cập nhật dùng cho máy đã cài 2.2.6 đến 2.2.30, chưa ký số.

SHA-256 của VietnameseSubtitleAIDubberPro_Update_2.2.31.exe

`79516f05c27fbe30a6a101abab890515bfc7a7aa1a9aed1b858f89f4722e6bd2`

## Kiểm tra khi triển khai trên Windows

1. Lưu và đóng app. Sao lưu dự án đang dở rồi cập nhật. Kiểm tra số phiên bản, tab Đọc sách và trạng thái không còn Drive.
2. Thử tạm dừng một sách ngắn, đóng và mở lại. Kiểm tra các đoạn đã đọc được dùng lại và MP3 phát được.
3. Thử bản sao dự án video với cả MP4 Nhanh và Bình thường. Kiểm tra đồng bộ đầu, giữa và cuối video trước khi xóa đệm.
