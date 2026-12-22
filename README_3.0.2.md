# Video Dubber Pro 3.0.2 — Thanh lọc V2

## Cài đặt
Nếu cài lần đầu, tải `VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.exe` từ [GitHub Releases](https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI/releases) khi asset đã được đăng, hoặc nhận từ chủ dự án. Full Setup không yêu cầu bản cũ.

Nếu cập nhật bản đã cài: tạm dừng các job đang chạy, chờ lưu tiến độ, đóng Video Dubber Pro và chạy Update_3.0.2.exe. Đây là bản cập nhật tích lũy, dùng với bản nền Windows đã cài. Không cần cài Python, tải mô hình mới hoặc nhập lại Excel. Bản cập nhật giữ các folder dự án, queue và voice cache.

## Sử dụng
- Biên tập → Thanh lọc → chọn chế độ → Xem trước thanh lọc. Bảng luôn cho xem toàn bộ lời thoại, các nguyên nhân và sửa đổi. Chọn dòng rồi dùng gợi ý, xóa hoặc gộp. Với hai câu trùng đã được xác nhận, chọn cả hai và bấm **Giữ câu sau ở mốc đầu** để giữ lời tốt hơn ở lần bắt đầu sớm nhất.
- Cài đặt → Thanh lọc V2 → Cập nhật dữ liệu Thanh lọc để tìm, lọc và quản lý kho. Lưu chế độ trong Cài đặt để dùng cho phim sau.

| Chế độ | Hành vi |
|---|---|
| An toàn | Chuẩn hóa Unicode và khoảng trắng, cảnh báo; chỉ loại dòng rỗng thật |
| Cân bằng (mặc định) | Thêm sửa lỗi đủ điều kiện, gộp các phát hiện OCR liên tục trùng chính xác, giữ ứng viên có rủi ro để rà soát |
| Chuyên sâu | Cân bằng và AI cục bộ kiểm tra thêm đoạn nghi vấn, có thể dùng model đã cài trong Cài đặt |

Auto Process và OCR → TXT → AI thực hiện bước AI theo quy trình đã chọn. Cân bằng chỉ gửi câu có cờ nghi vấn; Chuyên sâu mở rộng bằng bộ phát hiện câu khó. Trong An toàn, nếu người dùng chủ động chọn một workflow có AI thì vẫn thực hiện bước AI theo lựa chọn đó. OCR → TXT chỉ chạy Python. Voice → MP3 và Voice → MP4 giữ nguyên dữ liệu, cache và cách chọn audio.

## Cơ sở dữ liệu và học lỗi
860 quy tắc từ List_common_errors.xlsx v4 (EP1–24) có sẵn, 42 quy tắc trong danh sách có thể tự động sửa nếu khớp đúng điều kiện, không có từ bảo vệ hoặc xung đột. 87 quy tắc ưu tiên chạy thử trong Excel vẫn có thể lọc riêng trong kho. Mọi quy tắc có rủi ro sửa nhầm, đặc biệt tên riêng, phủ định, số, chữ ngắn và trường hợp trùng có lời mới, được đưa vào rà soát.

- Nhập Excel để cập nhật bộ quy tắc, giữ quy tắc đã học và có backup. Nhập TXT với từng dòng chữ sai = chữ đúng sẽ đưa các cặp mới vào Chờ duyệt. Không thực thi Python hoặc Regex tùy ý từ Excel; các mẫu phức tạp của bộ gốc chỉ dùng phát hiện.
- Học từ transcript: chọn bản gốc và bản đã biên tập (TXT/SRT). App đối chiếu ID, mốc và vai, lấy các thay thế nhỏ có độ tương tự, loại trùng bằng chứng. Sau khi duyệt bản Thanh lọc hoặc kết quả AI/VietCheck trong Biên tập, app cũng lưu ứng viên mới.
- Chọn quy tắc chờ duyệt và **Duyệt làm gợi ý**. Nếu muốn tự động sửa từ những lần sau, cần xác nhận bằng **Duyệt tự động** với bằng chứng từ ít nhất hai nguồn dự án và không xung đột các từ được bảo vệ. Các quy tắc đã học có thể khôi phục về backup.
- Nhập tên riêng hoặc cụm từ phải giữ tại phần bảo vệ. Tên riêng đã cấu hình trong mỗi dự án cũng được dùng để chặn sửa.

## Tệp được lưu
- `%LOCALAPPDATA%\\VietDubPro\\Studio21\\Dictionary\\Cleaning\\rules.json`, Backups (chỉ tạo sau khi thay đổi kho).
- `Projects/project-.../Cleaning/` chứa rules-*.json, *-original.txt, *-report.json, *-review.txt và History của những lần sửa thủ công.
- Bản transcript chính vẫn được lưu trong TXT của dự án. Mốc và vai giữ nguyên, trừ thao tác gộp/xóa được người dùng xác nhận hoặc OCR liên tục xác nhận trùng nguyên văn. Các tác vụ đã xếp hàng lưu bản quy tắc tại lúc thêm. Resume dùng checkpoint và snapshot cũ (kể cả Thanh lọc chuyên sâu mở từ Biên tập); sửa job rồi Save to Queue mới lấy kho hiện tại.

Lưu ý: các đề xuất bỏ watermark, chữ rác hoặc trùng gần đúng vẫn cần duyệt. Không tự xóa câu có nghĩa dựa trên tỷ lệ ký tự. Bước cảnh báo TTS dài chỉ đánh dấu, không tự cắt lời hay thay mốc. Phần quy tắc Python có thể chạy ngoại tuyến, không cần Qwen. Độ chính xác ngữ nghĩa cần tiếp tục thử với phim khác.
