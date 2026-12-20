# Video Dubber Pro 2.2.30

Lưu dự án, đóng mọi cửa sổ ứng dụng rồi chạy VietnameseSubtitleAIDubberPro_Update_2.2.30.exe trên máy đã cài 2.2.6–2.2.29. Gói cập nhật chỉ chứa mã ứng dụng. Giữ nguyên thư mục dự án và thư mục Voices.

## Đọc sách

1. Dán văn bản hoặc nhập TXT. Chọn **Lọc văn bản** để bỏ bảng, hình, URL và nối dòng bị ngắt. Xem lại báo cáo vì tên riêng, câu ngắn và ngôn ngữ có thể nhận sai. **Hoàn tác lọc** trả lại bản ngay trước lần lọc gần nhất. Trong History có bản gốc, báo cáo và bản trước khi hoàn tác. Tệp TXT đầu vào được giữ nguyên.
2. **Process Transcript** chia nội dung hiện tại thành đoạn tối đa 15 chữ, không lọc lại. Có thể sửa câu và nhãn VI hoặc EN trong bảng.
3. **Xuất bảng TXT** ghi toàn bộ bảng UTF-8, các cột cách nhau bằng tab. Với EN, cột cuối hiển thị phiên âm hoặc Unknow nếu thiếu. Tệp phụ _Unknow.txt chỉ liệt kê từ chưa có, giữ phân biệt chữ hoa và chữ thường. Nếu trùng tên, tệp phụ mới có số thứ tự.
4. Điền cách đọc sau dấu bằng, hoặc nhờ AI hoàn thiện danh sách. Vào **Cập nhật ký tự đọc tiếng → Nhập TXT**, kiểm tra, nghe thử, rồi **Lưu và áp dụng**. Không nhập dòng chưa điền. Có thể thêm nguyên cụm như Google Drive = gu gồ đờ rai vờ. Cụm dài được ưu tiên. Dùng (?i)Welcome = queo com để áp dụng cả welcome và WELCOME. Với AI nên giữ phân biệt hoa thường để không thay từ tiếng Việt “ai”.
5. **Giọng AI** chứa lựa chọn giọng Anh. Khi chưa có Piper English, chọn đồng ý dùng giọng Việt hoặc chọn Không để cài thêm giọng Anh hay chọn Edge TTS. Edge TTS cần Internet và xác nhận. Giọng Việt có thể phát âm khác người bản ngữ. Khi đã có phiên âm, cụm từ dùng giọng Việt. Đoạn tiếng Anh chưa có phiên âm vẫn được thử đọc. Nếu lỗi tổng hợp riêng đoạn đó, app có thể bỏ qua và ghi tệp .skipped.txt bên cạnh bản xuất. Kiểm tra tệp này. Nếu tất cả đều lỗi, ứng dụng báo lỗi và không xuất bản rỗng.
6. **Tạm dừng** giữ tiến độ. Mở lại đúng dự án rồi **Tiếp tục đọc**. Nếu đổi giọng Anh sau lỗi, bấm **Tạo giọng AI và xuất** để dùng lại các câu Việt có trong bộ đệm. **Hủy lượt đọc** bỏ mốc của lượt đang chọn sau khi xác nhận. File gốc, đoạn đã tạo và bản xuất vẫn còn.
7. Cuộn chuột trên ô số, thanh kéo và hộp chọn đang đóng sẽ không đổi giá trị. Nhấp chọn hoặc dùng bàn phím khi cần điều chỉnh.

## Từ điển

Thư mục %LOCALAPPDATA%\VietDubPro\Studio21\Dictionary chứa pronunciation.txt, pronunciation.bak sau lần lưu và suggestions.txt cho các từ chờ duyệt. Sao chép từ điển sang máy khác nếu cần dùng cùng cách đọc. Các dự án cũ vẫn đọc thiết lập riêng. Quy tắc toàn cục cùng khóa được ưu tiên. Lưu thay đổi trước khi đóng cửa sổ. Bản sao trước nằm trong mục Khôi phục bản trước, cần Lưu và áp dụng để xác nhận.

Qwen3 cục bộ là tùy chọn. Phát hiện từ mới chỉ gợi ý ứng viên. AI đề xuất cách đọc xử lý tối đa 500 ứng viên mỗi danh sách, chia lượt 24 từ và lưu suggestions_ai.txt. Duyệt từng mục hoặc nhập tệp đã kiểm tra. Không tự gửi sách lên mạng, không huấn luyện mô hình. Danh sách Unknow khi xuất TXT không có giới hạn 500 từ.
