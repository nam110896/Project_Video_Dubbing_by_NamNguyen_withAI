# Video Dubber Pro 2.2.28

Lưu công việc, đóng các cửa sổ ứng dụng, chạy Update trên bản Windows đã cài 2.2.6–2.2.27. Không cần gỡ bản cũ. Muốn cài mới, dùng Full Setup trước. Xem README.md để chạy mã nguồn.

## Đọc chữ
Chọn Anh • Đa khung và khoanh vùng. App đối chiếu tối đa ba khung trên từng khoảng phụ đề. Giữ mốc thời gian, yêu cầu hai kết quả đồng thuận trước khi sửa và bảo vệ chữ số có độ tin cậy cao. Quét phụ đề để giữ tiếng Anh ở Biên tập. Có thể xuất SRT hoặc chuyển sang Đọc sách → Lấy văn bản từ Biên tập. Auto Process ngoại ngữ vẫn dịch sang Việt. Sách nói không giữ mốc thời gian của video.

## Đọc sách
Dán văn bản hoặc nhập TXT. Bật lọc để bỏ bảng, khối ký hiệu, đường dẫn, đầu và chân trang. Nhấn Process Transcript rồi Xem phần đã lọc trong phiên hiện tại. Có thể tắt lọc và chạy lại từ nguồn. Bảng gồm các đoạn tối đa 15 đơn vị phân tách bởi khoảng trắng. Nhấp đúp cột VI / EN để chỉnh giọng cho đoạn nhận diện sai. Tên riêng, ngôn ngữ dùng chữ Latin, bảng thiếu dấu phân cột và từ viết tắt có thể bị nhầm. Bản nguồn vẫn nằm trong dự án. Sửa chính tả dùng một số quy tắc giới hạn, không diễn giải lại bài viết.
 
Dùng chung giọng Việt với video lấy Vai A. Lượt sách dở được ưu tiên giữ giọng khi mở lại. Có thể lấy thông số từ Giọng AI để thay đổi. Chọn giọng Anh riêng. Giao diện xử lý theo từng nhóm giọng rồi ghép lại đúng thứ tự. File giọng đã tạo được lưu riêng theo nội dung và thông số.

- Offline: Tải giọng Anh mở https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium . Tải en_US-lessac-medium.onnx và en_US-lessac-medium.onnx.json vào cùng thư mục. Nhấn Cài giọng Anh, chọn file .onnx. Model chưa đi kèm Update. Xem MODEL_CARD của giọng trước khi sử dụng.
- Online: Chọn Jenny hoặc Guy của Edge TTS và cho phép gửi phần tiếng Anh. Không tự chuyển từ offline sang online.
- Model .onnx cài theo từng máy. Chỉ cài model từ nguồn tin cậy. Khi chuyển máy cần cài giọng tương ứng.

## Giao diện
Cài đặt → Language / Ngôn ngữ và Theme / Giao diện. Chọn English hoặc Tiếng Việt, Light / Shine hoặc Dark. Lưu theo máy. Một số hướng dẫn, lỗi và trạng thái động vẫn bằng tiếng Việt.

## Drive Connection
Tải theo link thủ công là tùy chọn. Tải và giải nén rclone Windows từ https://rclone.org/downloads/ . Chọn rclone.exe và đăng nhập qua trình duyệt. Chỉ dùng bản chính thức. rclone dùng quyền toàn bộ Drive để làm việc với thư mục hiện có. Tệp xác thực nằm tại %LOCALAPPDATA%\VietDubPro\Drive28\rclone.conf. Bảo vệ thư mục này, không chia sẻ kèm dự án. Quên vị trí xóa cấu hình cục bộ. Có thể thu hồi quyền trong tài khoản Google.
Dán liên kết https://drive.google.com/drive/folders/... lấy từ đúng tài khoản. Kiểm tra link, chọn MP4, Upload và xác nhận. Chức năng này kiểm tra kích thước và ID sau khi gửi, giữ MP4 trên máy, từ chối ghi đè nội dung khác. Khi lỗi có thể thử lại. Chưa hỗ trợ tiếp tục từ byte đã tải sau khi tắt app. Auto Process dùng Drive for desktop như cũ.

## Kiểm thử
Chạy python -m pytest -q tests/test_release28.py tests/test_book27.py. Đặt DUB_SAMPLES trỏ đến thư mục có 5 mẫu TXT nếu muốn kiểm tra lại. Các mẫu riêng tư không đóng gói. Kiểm thử OCR thật dùng Tesseract tiếng Anh trên Linux. Giọng và Drive được mô phỏng. Cần kiểm tra trên Windows với model, tài khoản Google và rclone thật.

## Third-party notices
core/profiles28.py contains reduced trigram profiles derived from langdetect 1.0.9 (Apache 2.0), with attribution and license embedded in that module. rclone and English Piper weights are optional external downloads.
