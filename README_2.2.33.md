# Video Dubber Pro 2.2.33

Lưu công việc, đóng app và chạy VietnameseSubtitleAIDubberPro_Update_2.2.33.exe trên Windows 10/11 x64 đã cài phiên bản 2.2.6 đến 2.2.32 ở vị trí mặc định. Kiểm tra số phiên bản sau khi mở lại.

## Quét và lưu

- Hồ sơ mới dùng **Việt • Đa khung**. Nếu đã lưu lựa chọn OCR khác, chọn lại trong Cài đặt rồi lưu hồ sơ. Khi chưa khoanh vùng, app quét toàn chiều rộng của 25% dưới hình. Vùng tự chọn được ưu tiên.
- **Quét phụ đề + Thanh lọc** tự lọc tiếng Việt. Có thể tắt gộp trùng. Nếu bước thanh lọc bổ sung loại hết lời, app giữ kết quả quét trước bước này. **Hoàn tác** ngay sau quét để xem bảng thô. Với ngoại ngữ, giữ cách lọc của bộ OCR tương ứng.
- Ví dụ mở phimA.mp4 sẽ tạo %LOCALAPPDATA%\VietDubPro\Studio21\Projects\project-phimA\phimA_transcript.txt. Tên thư mục có thể có thêm số khi trùng tên. Dự án di động lưu TXT trong State.
- TXT dùng UTF-8, gồm số thứ tự, mốc bắt đầu và kết thúc, vai và lời thoại. Giữ cả thư mục để mở lại đúng dữ liệu OCR, cấu hình và tiến độ. Dự án cũ giữ bản transcript.json ban đầu để dự phòng. Dùng 2.2.33 trên cả hai máy. Nếu sửa TXT ngoài app, hãy đóng app trước. Khi nội dung tệp thay đổi, app yêu cầu rà soát lại các dòng do thông tin độ tin cậy và căn giọng cũ có thể sai.

## Biên tập

**Thanh lọc → Xem trước thanh lọc** hiện cả mục không đổi. Bỏ dấu chọn để giữ câu gốc. **Rà Soát OCR** chỉ hiện dòng chưa duyệt có độ tin cậy dưới ngưỡng. Ctrl hoặc Shift để chọn nhiều mục. Có thể gộp lời cùng vai, xóa, duyệt hoặc nhấp đúp sửa. Khi gộp, nên chọn các câu liền nhau. Gộp thủ công nối nội dung và giữ mốc đầu. Những dòng được sửa hoặc gộp thủ công sẽ được duyệt. Dùng Đặt lại để làm lại từ danh sách đề xuất, Hủy để bỏ thay đổi hoặc Lưu và áp dụng để ghi TXT.

**MP4 • Giọng AI nâng cao** nằm cạnh **Tạo thẳng MP4**. Chọn bộ đọc trong tab Giọng AI trước. Cửa sổ nâng cao dùng chung vai A/B/C, tốc độ, giới hạn đến 1,35×, cao độ nếu bộ đọc hỗ trợ, thời gian mượn và chồng lời. VieNeu có lựa chọn 8 hoặc 16 bước. Áp dụng sẽ cập nhật tab Giọng AI và gọi quy trình xuất theo chế độ Nhanh hoặc Bình thường đang chọn.
