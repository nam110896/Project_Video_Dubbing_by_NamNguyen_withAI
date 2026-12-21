# Video Dubber Pro 2.2.31

## Nâng cấp trên Windows

Dành cho máy đã cài 2.2.6 đến 2.2.30 ở vị trí mặc định. Tạm dừng các lượt đang chạy, lưu và đóng mọi cửa sổ app. Sao lưu dự án quan trọng trước khi cập nhật. Chạy VietnameseSubtitleAIDubberPro_Update_2.2.31.exe rồi kiểm tra số phiên bản trên thanh tiêu đề. Trình cập nhật lưu mã cũ trong thư mục backup_before_2.2.31 bên cạnh ứng dụng. Gói này không kèm mô hình AI hay bộ cài mới.

## Đọc sách

1. Chọn **Sách mới** và nhập văn bản, hoặc bấm **Nhập TXT**. App lưu sách tại `%LOCALAPPDATA%\VietDubPro\Studio21\Projects`. Tệp SachA.txt tạo SachA_read_project. Văn bản gõ tay dùng user_read_project. Dự án trùng tên được đánh số để giữ bản cũ. Muốn thay nội dung trong cùng dự án, sửa ô văn bản rồi phân đoạn lại. Có thể khôi phục bản đã phân đoạn trước đó.
2. Chọn **Lọc văn bản**. Kiểm tra dòng gốc, lý do và nội dung sau lọc. Bỏ chọn dòng cần giữ hoặc nhấp đúp cột Sau để sửa. Bấm **Áp dụng** hoặc **Hủy**. Kiểm tra thủ công tên riêng, số liệu, bảng và tiếng Anh vì nhận diện ngôn ngữ có thể sai.
3. Chọn **Process Transcript**. Giữ Ctrl hoặc Shift để chọn nhiều hàng. Chỉ gộp các hàng liên tiếp với tổng tối đa 15 chữ. AUTO cho phép tách lại ngôn ngữ khi đọc câu ghép. Nút hoàn tác bảng khôi phục lần gộp hoặc xóa gần nhất.
4. Chỉnh vai A và giọng Anh tại **Giọng AI**. Tùy chọn ưu tiên giọng Anh bỏ qua phiên âm Việt của các đoạn EN. Khi thiếu Piper English, có thể cài giọng hoặc đồng ý dùng giọng Việt thay thế. Kiểm tra các đoạn bị bỏ qua trong tệp .skipped.txt nếu có.
5. Bấm **Tạo giọng AI và xuất**. Định dạng mặc định tạo SachA_read.mp3 cạnh transcript.txt. Tệp xuất trùng tên được đánh số. Dự án còn có source.txt, book.json, transcript.json, các thư mục Runs, Voices và History. Khi đã bắt đầu đọc, progress.json phản ánh lượt gần nhất. Dữ liệu từng lượt nằm trong Runs.
6. **Tạm dừng** giữ các đoạn hoàn tất. Để chuyển máy, đóng app, sao chép cả thư mục, mở bằng **Mở thư mục dự án** trên máy đã cài giọng tương ứng rồi chọn **Tiếp tục**. Hãy dùng cùng từ điển phát âm trên hai máy. **Hủy lượt đọc** xóa mốc tiếp tục của lượt đó, giữ văn bản, đoạn âm thanh và bản xuất. Sách cũ ở Studio21/Books vẫn mở được.
7. **Dọn dẹp dự án sách** dọn tệp đệm giọng khi không còn lượt dở. Dọn tự động mặc định tắt. Khi bật, app chỉ dọn sau khi xuất thành công, không bỏ sót đoạn và không dùng Azure hay Google TTS. Dọn xong sẽ cần tạo giọng lại nếu muốn ghép lại.

## Xử lý video và lỗi

- Trong **Cài đặt → Lưu trữ và khôi phục**, chọn 0 đến 5 lần thử lại. Mặc định tối đa 3 lần cho một tác vụ, chờ 20 giây mỗi lần. Bấm **Thử ngay** để bỏ qua thời gian chờ. Có thể tạm dừng hoặc hủy. Lỗi cấu hình và thao tác dừng chủ động không tự chạy lại. Tránh tự gửi lại yêu cầu tạo giọng trả phí. Qwen3 tích hợp giảm nhóm khi bị ngắt trong lúc duyệt.
- Nếu thiếu Inst HQ 3, chọn Basic, MP4 Nhanh nếu đang xuất MP4, mở Trộn âm để nhập mô hình hoặc tạm dừng. Chọn Basic sẽ thay chế độ trộn hiện tại. Chế độ nhanh giữ mức âm gốc đã chọn.
- Trong **Xuất**, chọn đúng MP3 rồi bấm **Kiểm tra và đồng bộ lại bản đọc**. Đặt .timing.json cạnh MP3 để kiểm tra câu và thời gian. Nếu không có tệp này, app chỉ kiểm tra thời lượng. Khi lời hoặc mốc sai thật, xác nhận để tạo bản đọc mới từ những đoạn còn khớp rồi xuất lại. Dữ liệu cũ thiếu thông tin đối chiếu có thể cần tạo lại.
- Chọn **Xuất → Quét sạch** hoặc **Cài đặt → Vệ sinh bộ nhớ** để xem tệp và dung lượng trước khi xác nhận. Chọn hết có thể xóa bản xuất đã ghi nhận. Dữ liệu sách được dọn riêng. Không chọn xóa tài liệu cần giữ.
- Đã gỡ Drive Connection và thao tác tải lên trong Auto Process. Dữ liệu đã có trên Drive không bị tác động. Mã Drive cũ trong gói nguồn chỉ phục vụ kiểm thử lịch sử và đóng gói bản cũ.
