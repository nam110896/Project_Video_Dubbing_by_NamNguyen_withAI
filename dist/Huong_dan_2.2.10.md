# Video Dubber Pro 2.2.10 • Google Drive cá nhân

Đóng app và chạy VietnameseSubtitleAIDubberPro_Update_2.2.10.exe trên Windows 64-bit đã cài bản 2.2.6 đến 2.2.9 ở vị trí mặc định. Trình cập nhật chưa ký số. Không cần Google Cloud, JSON hay rclone. Video Dubber không yêu cầu mật khẩu, cookie hoặc mã đăng nhập Google.

## Đồng bộ tự động sau khi xuất MP4

1. Mở **Drive Connection → Mở Drive cho máy tính**. Nếu máy chưa có ứng dụng Google Drive, dùng [bản chính thức của Google](https://www.google.com/drive/download/). Đăng nhập tài khoản chứa phim trên máy. Nếu đã có Drive chạy, kiểm tra tài khoản bằng biểu tượng Drive ở khay hệ thống.
2. Bấm **Chọn thư mục**. Trong File Explorer, tìm Google Drive của đúng tài khoản, vào My Drive rồi chọn thư mục tương ứng với **Phim/Movie**. Trong ảnh, đây là một tên duy nhất. Windows có thể hiển thị tên khác vì có dấu gạch chéo. Đối chiếu các thư mục con như Sát Thủ 567 trước khi chọn. Bạn cũng có thể dán đường dẫn đầy đủ từ File Explorer rồi bấm **Kiểm tra và lưu**.
3. Xác nhận vị trí. Video Dubber tạo và xóa một tệp thử nhỏ để kiểm tra quyền ghi. Thư mục thường trên máy cũng có thể ghi được, nên cần chọn đúng thư mục Google đang đồng bộ. App không xác minh tài khoản Google từ đường dẫn máy tính.
4. Bấm **Gửi một MP4** và thử với video ngắn. Đợi Drive đồng bộ rồi kiểm tra trên web. Nếu chưa thấy, kiểm tra đúng tài khoản, trạng thái đồng bộ, mạng và dung lượng Google.
5. Vào **Cài đặt → Tải file lên Drive** và bật **Tải MP4 sau Auto Process**. Nếu cần, bật thêm cho xuất thủ công và PROCESS TO MP4. Các lựa chọn này tắt khi đổi vị trí. Nếu ổ Drive thay đổi hoặc mất kết nối, chọn lại và thử lại. App không tự tạo thư mục thay thế khi mất ổ.
6. Sau khi xuất, Video Dubber giữ file gốc trên máy, chép MP4 vào thư mục đã chọn và thêm số nếu trùng tên. Nếu MP4 đã ở trong thư mục đích, app không sao chép thêm. Google Drive cho máy tính chịu trách nhiệm tải lên. Chỉ xóa bản riêng trên máy sau khi kiểm tra bản trên web.

## Chỉ đăng nhập trên trình duyệt

Nút **Mở Google Drive trên web** mở [Google Drive](https://drive.google.com/?authuser=0). Chọn đúng tài khoản. Mở thư mục Phim/Movie, sao chép địa chỉ trên thanh trình duyệt, dán vào ô **Mở nhanh thư mục trên web** và chọn **Lưu và mở link**. Để tải thủ công, kéo MP4 từ File Explorer vào cửa sổ Drive. Link web chỉ dùng để mở nhanh. Đăng nhập trên web không cấp quyền upload tự động cho Video Dubber.

## An toàn dữ liệu

**Quên vị trí** tắt tự tải, xóa link web và thông tin kết nối cũ 2.2.9 trên máy. Tài khoản Google vẫn đăng nhập trong các ứng dụng của Google. App giữ danh sách đường dẫn từng dùng làm đích để loại trừ khi vệ sinh bộ nhớ. Tránh xóa trực tiếp trong thư mục đồng bộ vì Google có thể đồng bộ thao tác xóa.

Giao diện, sao chép và xử lý lỗi được thử trên Linux bằng Qt và thư mục cục bộ. Chưa kiểm thử trên Windows với tài khoản Google thực.
