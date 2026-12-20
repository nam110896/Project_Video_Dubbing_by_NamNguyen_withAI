# Video Dubber Pro 2.2.18 • Tối ưu theo từng máy

Lưu dự án, đợi tác vụ tạm dừng xong và đóng ứng dụng. Cài bản cập nhật trên từng máy đã cài 2.2.6–2.2.17. Mở Property và xem Hiệu suất trên máy này. Bản cập nhật dùng mô hình và runtime của bản đã cài.

## Thiết lập

- Auto Optimize mặc định chọn Low Memory nếu RAM tối đa 9 GiB hoặc máy có tối đa 4 luồng logic. Máy dưới 24 GiB hoặc dưới 12 luồng còn lại dùng Balanced. Máy lớn hơn dùng Maximum Performance.
- Tối đa lần lượt 2, 4 hoặc 8 worker local. Custom đặt trần 1–10. Chọn chế độ và bấm Áp dụng khi app rảnh. Khôi phục Auto để trở về tự động.
- Mỗi máy lưu lựa chọn và báo cáo đo gần nhất trong thư mục dữ liệu VietDubPro của tài khoản Windows. Số worker VieNeu và Piper tính riêng trên máy đang chạy. Các WAV đã hoàn thành được nhận lại theo nội dung, giọng và thông số âm thanh. Mở nguyên thư mục dự án và chọn Tiếp tục khi chuyển máy.
- Máy A với 4 luồng và RAM khả dụng 1,64 GiB bắt đầu với một worker VieNeu, tối đa 3 luồng ONNX. Low Memory ưu tiên 8 bước khi khởi tạo cấu hình mới. Dự án và hồ sơ đã lưu giữ số bước cũ. Thay đổi 8/16 bước sẽ tạo bộ WAV khác.
- Cài đặt này điều phối theo CPU và RAM. Không tự đổi sang dịch vụ Internet, cài CUDA hoặc đổi giọng. Mức RAM dự phòng là mục tiêu ước lượng, không phải giới hạn cứng do hệ điều hành áp đặt.

## Xử lý phim dài

- Hàng đợi suy luận VieNeu/Piper chỉ nhận tối đa một câu mỗi worker trong một đợt. Mỗi worker tái sử dụng mô hình đến khi đổi cấu hình hoặc kết thúc. Bảng lời thoại và danh sách tham chiếu WAV vẫn nằm trong RAM.
- Sau mỗi đợt, nếu CPU trên 95% liên tiếp hai lần hoặc thiếu RAM, ứng dụng có thể giảm mức song song. Khi RAM khả dụng dưới 500 MiB ở điểm kiểm tra TTS, OCR hoặc dịch NMT, app đợi tới khi còn ít nhất 1 GiB. Có thể bấm tạm dừng trong lúc đợi. Độ trễ phụ thuộc thời gian hoàn thành câu hoặc nhóm hiện tại.
- Dịch NMT ở chế độ tiết kiệm dùng tối đa 4 dòng mỗi nhóm. Khi chuyển sang quét, tạo giọng hay trộn âm ở chế độ tiết kiệm, app dọn bộ nhớ đệm dịch và đóng máy chủ Qwen/Ollama do app quản lý. Nút Giải phóng RAM cũng thực hiện thao tác này lúc rảnh. Không xóa tệp đầu vào, WAV hoặc dự án.
- Giữ cách trộn âm theo khối và bổ sung RF64 cho tệp nền MDX dài vượt giới hạn WAV thông thường. Các bước FFmpeg và phần mềm ngoài có mức sử dụng RAM riêng.

## Đo thực tế

Trong Property, bấm Đo cả VieNeu và Piper. Mỗi bộ đọc chạy lần lượt với ba câu mặc định ở tốc độ 1×, một worker. Kết quả so sánh tốc độ tạo giọng, không tự đổi giọng dự án. Bấm Xuất báo cáo TXT sau khi đo hoặc trong lúc chạy phim. Không tự gửi báo cáo.

Đã thử giao diện Qt trên Linux, cấu hình giả lập, WAV mẫu và chuyển project. Chưa đo hiệu suất máy Windows thực, chưa thử phim 5 tiếng hoặc triển khai tiến trình hệ điều hành riêng cho từng AI. Mã nguồn không kèm runtime và trọng số mô hình lớn.
