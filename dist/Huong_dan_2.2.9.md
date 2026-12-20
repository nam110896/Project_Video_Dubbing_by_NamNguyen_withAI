# Video Dubber Pro 2.2.9

## Cập nhật trên Windows

Lưu dự án, đóng mọi cửa sổ Video Dubber và chạy VietnameseSubtitleAIDubberPro_Update_2.2.9.exe. Bản cập nhật dùng thư mục cài đặt mặc định của phiên bản 2.2.6, 2.2.7 hoặc 2.2.8. Trình cài sao lưu mã cũ trong backup_before_2.2.9. Bản sao này chỉ lưu mã chương trình. Hãy sao lưu riêng các dự án quan trọng trước khi vệ sinh bộ nhớ.

Dùng menu trên cùng để chuyển nhanh giữa 12 tab. Bạn có thể cắt, trộn và xuất MP4 trên máy khi chưa kết nối Drive.

## Kết nối Google Drive

1. Trong [Google Cloud](https://console.cloud.google.com/), chọn hoặc tạo dự án cá nhân. Vào [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com) và chọn Enable cho đúng dự án.
2. Trong Google Auth Platform, khai báo Branding và Audience. Nếu chọn External và đang ở Testing, thêm email đăng nhập vào Test users. Ở Data Access, thêm phạm vi https://www.googleapis.com/auth/drive.file cho chế độ mặc định.
3. Vào [Clients](https://console.cloud.google.com/auth/clients), chọn Create client, chọn Desktop app và tải tệp JSON. Giữ tệp trên máy riêng, không gửi vào chat.
4. Trong **Drive Connection**, bấm **Đăng nhập bằng JSON**, chọn tệp, đăng nhập bằng trình duyệt và quay lại app. Máy cần cho phép trình duyệt quay về 127.0.0.1. Thông tin gia hạn đăng nhập được mã hóa bằng Windows DPAPI cho người dùng hiện tại.
5. Cách ít quyền nhất là bấm **Tạo thư mục ở My Drive**. App tạo thư mục, kiểm tra quyền thêm tệp và lưu ID nếu thành công. Kiểm tra lại email và tên thư mục được hiển thị.
6. Để chọn một thư mục khác, dán đường dẫn hoặc ID và bấm **Kiểm tra và lưu**. Nếu Google từ chối truy cập thư mục có sẵn, có thể dùng thư mục mới như bước 5. Tùy chọn quyền toàn bộ Drive cần thêm phạm vi https://www.googleapis.com/auth/drive vào Data Access và đánh dấu trước khi đăng nhập lại. Đây là quyền rộng, bao gồm đọc, chỉnh sửa và xóa mọi tệp. Chỉ dùng khi bạn chấp nhận phạm vi này. Tổ chức có thể chặn quyền. Kiểm tra thất bại sẽ giữ ID đã lưu trước đó.
7. Bấm **Mở trên Drive** để kiểm tra vị trí đã lưu. Nên thử **Tải một MP4 lên** với một đoạn ngắn trước khi chạy phim dài. Khi đăng nhập lại thành công, chọn lại thư mục và bật lại các tùy chọn upload.
8. **Quên đăng nhập** xóa thông tin xác thực trên máy. Muốn thu hồi quyền phía Google, hãy vào [kết nối tài khoản](https://myaccount.google.com/connections). Nếu phiên thử nghiệm hết hạn, đăng nhập lại.

## Tải MP4 và dọn sau xuất

Trong **Cài đặt → Tải file lên Drive**, Google Drive là dịch vụ mặc định. Hai tùy chọn tải đều tắt ban đầu và được lưu riêng trên máy. Tùy chọn Auto Process cũng xuất hiện trong tab Đọc chữ. Tùy chọn thủ công áp dụng cho Xuất MP4, Tạo thẳng MP4 và PROCESS TO MP4. Cắt và ghép video lưu trên máy. Có thể tải các tệp này từ Drive Connection.

Ứng dụng gửi riêng MP4, tạo tệp mới kể cả khi trùng tên. Trong khi tải, nếu mất mạng tạm thời, app thử tiếp tục theo lượng dữ liệu Google đã nhận. Sau khi hoàn tất, app đối chiếu thư mục, kích thước và MD5. Nếu hủy, đóng app hoặc gặp lỗi kéo dài, kiểm tra thư mục Drive trước khi tải lại thủ công để tránh bản trùng.

Mặc định app dọn bản xem thử và đệm OCR, AI, giọng mới tạo trong phiên sau khi xuất MP4 thành công. Bản MP4, MP3, thông tin căn giờ, báo cáo và transcript vẫn còn trên máy. Nếu muốn chỉnh tiếp nhiều lần hoặc dùng giọng trả phí, có thể tắt tự dọn để tái sử dụng bộ đệm.

## Vệ sinh bộ nhớ

1. Lưu bản cần giữ ngoài thư mục làm việc. Vào Cài đặt và bấm **Vệ sinh bộ nhớ**. Đợi danh sách sắp theo dung lượng.
2. Kiểm tra đường dẫn. Bỏ chọn tệp cần giữ. Bản cũ nhận diện bằng báo cáo và dung lượng MP4 được bỏ chọn ban đầu. **Chọn hết** bao gồm các bản cũ đang hiển thị.
3. Bấm **Xóa đã chọn**, kiểm tra tổng dung lượng và xác nhận. Thao tác xóa vĩnh viễn, đóng phiên, dọn bản xem thử và có thể xóa cả MP4 chưa tải lên. Nếu thư mục nằm trong vùng đồng bộ của Drive for desktop hoặc OneDrive, phần mềm đồng bộ có thể truyền thao tác xóa lên đám mây. App không gọi API xóa tệp trên Google Drive.

App ghi nhận đầu ra từ 2.2.9, bảo vệ tệp được nhập lại, bỏ qua liên kết và tệp đã thay đổi định danh. Dữ liệu nội bộ gồm bản nháp, lịch sử, đệm giọng, OCR và cơ sở dữ liệu dịch. Với bản cũ, app dò thư mục Videos/VietDub và thư mục xuất hiện tại. Để dò vị trí cũ khác, chọn lại thư mục cha ở tab Xuất rồi mở lại Vệ sinh bộ nhớ. Tệp đã di chuyển, đổi tên hoặc thiếu dấu hiệu nhận diện có thể còn lại. Cấu hình, đăng nhập, mô hình AI và bộ lọc được giữ nguyên.

## Cắt video

Mở tab **Cắt video**, chọn phim và kéo thanh phát. Dùng **Lấy mốc hiện tại** cho từng đầu hoặc nhập 00:02:15.203. Bấm **Xem** để kiểm tra. Chế độ chính xác mã hóa lại H.264/AAC. Chế độ nhanh sao chép luồng nên có thể lệch về khung hình chính trước đó. Bấm **Cắt và lưu MP4** và chọn tên mới.

## Phạm vi kiểm tra

Giao diện được chạy bằng Qt ngoài màn hình trên Linux, với FFmpeg và video thử thật. Các phản hồi Google và bước cấp token được mô phỏng. Cần kiểm tra trên Windows với tài khoản Google của bạn. Bản cập nhật chưa ký số. Gói mã nguồn không bao gồm bộ runtime và toàn bộ mô hình của bản cài đặt.
