# Kết quả kiểm thử Video Dubber Pro 3.0.2

## Bộ dữ liệu
- Workbook List_common_errors.xlsx v4, 860 ID duy nhất. Đọc trực tiếp bằng trình đọc XLSX chuẩn Python, so sánh toàn bộ bản ghi với JSON đóng gói.
- 783 mẫu được nhận dạng dưới dạng literal có biên từ. Các mẫu Regex phức tạp khớp chính xác bộ gốc dùng để phát hiện; mẫu nhập mới ngoài cú pháp literal không được thực thi.
- 42 quy tắc nằm trong danh sách tự động có điều kiện. Đối chiếu 231 bản ghi hiện hành với các quy tắc này trong sheet Doi_chieu, tất cả có nhãn KHỚP trong Excel. Bộ máy thực tế áp dụng đúng ID quy tắc ở 208 bản ghi. 23 bản ghi còn lại được giữ để xem xét do có từ bảo vệ, quy tắc dài hơn hoặc xung đột. Đây là số đối chiếu ứng viên, không phải độ chính xác trên 24 video gốc.
- Thử 20.000 đoạn tổng hợp, khoảng 1,6 giây cho bước phân tích Python (không tính OCR, Qwen, TTS, I/O báo cáo). Chưa đo trên Máy A và Máy B.

## Kiểm thử
Linux x64, Python 3.12, Qt offscreen, FFmpeg và Piper local.
- Lượt hồi quy gồm test_cleaning302, test_release33, test_release35, test_modes301, test_queue30: 34/34 đạt.
- Lượt cuối sau thay đổi checkpoint gồm test_cleaning302 (10 ca) và test_process15: 18/18 đạt. Hai lượt có ca kiểm thử trùng nhau.
- Các ca gồm bảo toàn ID/timeline/vai, Unicode, chữ hoa, biên từ, ví dụ hợp lệ và câu ngoại ngữ, số và phủ định, bảo vệ tên riêng, phát hiện trùng, từ điển snapshot/backup, học và duyệt ứng viên, ngăn Regex tùy ý, kiểm tra GUI, OCR/MP3/MP4 và tiếp tục xử lý.
- Kiểm tra 78 tệp giải nén trong updater trùng byte với ZIP nguồn, kiểm tra ZIP CRC và cú pháp Python.

## Giới hạn
Qwen trực tiếp chưa chạy vì thiếu mô hình GGUF. Các bài pipeline AI sử dụng mô phỏng. Chưa trực tiếp chạy installer trên Windows hoặc benchmark RAM trên máy 8/16 GB. Mẫu phức tạp hay có nhiều nghĩa cần kiểm duyệt; không tự động xóa tất cả chữ rác hoặc câu tương tự. Kết quả này ghi lại các ca kiểm thử ở lần xây dựng updater; chưa bao gồm kiểm thử cài đặt Full Setup trên Windows.

SHA-256 updater: 2e23108cdd4581825be1b8a80cf6dd162352b461aa331211c859130fb5d3962f
