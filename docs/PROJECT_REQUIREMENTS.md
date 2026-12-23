# Yêu cầu dự án

Mã cố định. VERIFIED dựa trên yêu cầu người dùng và mã liên quan. INFERRED là suy luận cần xác nhận. DEPRECATED giữ dấu vết quyết định đã gỡ. UNVERIFIED chưa đủ cơ sở để triển khai. Phạm vi lịch sử giới hạn trong hội thoại được cung cấp và tài liệu tại các commit liên kết.

| ID | Chức năng | Phân loại | Ưu tiên | Yêu cầu | Tiêu chí nghiệm thu |
|---|---|---|---|---|---|
| REQ-001 | FEAT-001 | VERIFIED | MEDIUM | Mở video, tua và phát đúng khung | Mở MP4 rồi tua đến 90 s và so hình với thời gian |
| REQ-002 | FEAT-002 | VERIFIED | MEDIUM | Duy trì vùng chữ, vùng tránh, bỏ đầu cuối và tần suất | Lưu vùng, mở lại rồi kiểm tra không có chữ ngoài vùng |
| REQ-003 | FEAT-003 | VERIFIED | MEDIUM | Giữ cả hai dòng và đúng thứ tự trong vùng dưới 25% | Thử hai dòng Việt và Anh rồi kiểm tra khi dòng trên đổi riêng |
| REQ-004 | FEAT-004 | VERIFIED | HIGH | Loại rác và dòng lặp, bảo toàn nghĩa, vai, số và mốc đầu | tests/test_restore314.py và đối chiếu tập 12, 13 |
| REQ-005 | FEAT-005 | VERIFIED | HIGH | Duyệt quy tắc đã học, sao lưu và giữ cấu hình mỗi lượt | tests/test_cleaning302.py với hai nguồn, khôi phục và thử quy tắc xung đột |
| REQ-006 | FEAT-006 | VERIFIED | MEDIUM | Sắp xếp, thay nhiều cụm, gộp, xóa, hoàn tác và xem dòng vàng | Sắp theo OCR, sửa hai hàng rồi bỏ chọn một hàng, lưu và mở lại |
| REQ-007 | FEAT-007 | VERIFIED | HIGH | Nhập xuất văn bản, giữ ID, vai, thời gian và dòng bị bỏ | Nhập và xuất lại SRT, so mốc, ID và mã BO |
| REQ-008 | FEAT-008 | VERIFIED | HIGH | Nhập VTT từ Drive hoặc dán YouTube, hiện tên, kiểm tra độ dài và cắt theo offset | tests/test_release310.py và test_release311.py, hủy khi chọn sai tập |
| REQ-009 | FEAT-009 | VERIFIED | MEDIUM | Kiểm tra theo lô, bảo vệ phủ định và giữ bản gốc khi AI sai | Ngắt giữa lô và tiếp tục, so ID, kiểm tra guard_ai |
| REQ-010 | FEAT-010 | VERIFIED | MEDIUM | Chọn model, ngôn ngữ nguồn đích, so kết quả và giữ timeline | Dịch offline 3 dòng, so hai model, phục hồi bản gốc |
| REQ-011 | FEAT-011 | VERIFIED | HIGH | Nhớ khóa Google theo máy, che khi hiển thị, không lưu trong dự án | tests/test_release305.py, kiểm tra lại sau mở app bằng khóa giả |
| REQ-012 | FEAT-012 | VERIFIED | HIGH | Giữ cấu hình A/B/C, chọn giọng cục bộ hoặc dịch vụ có xác nhận | Đổi giọng A sang B rồi trở lại A, xác minh cache và xác nhận chi phí |
| REQ-013 | FEAT-013 | VERIFIED | MEDIUM | Cài Piper, kiểm tra model và nghe mẫu mà không đổi giọng dự án | tests/test_release312.py và test_release313.py rồi thử nghe offline |
| REQ-014 | FEAT-014 | VERIFIED | HIGH | Giữ mốc, tốc độ tối đa đã chọn và cho phép chồng khi cần | Đặt 1.35× với câu dài, kiểm tra không mất cuối câu |
| REQ-015 | FEAT-015 | VERIFIED | HIGH | Điều chỉnh gốc, thoại, hiệu ứng và xử lý thiếu model tách nền | Thử có và không có Inst HQ 3, kiểm tra thông báo và âm lượng |
| REQ-016 | FEAT-016 | VERIFIED | HIGH | Nhanh dùng âm gốc 0–100%, giọng 100%, thường theo cấu hình trộn | Thử 0, 30, 100%, so thời lượng và stream video rồi đổi chế độ |
| REQ-017 | FEAT-017 | VERIFIED | HIGH | Phát hiện sai bảng và yêu cầu quyết định trước khi tiếp tục | Thử MP3 khác số hàng và từ chối, xác nhận không ghi đè |
| REQ-018 | FEAT-018 | VERIFIED | HIGH | Mở lại thư mục dự án trên máy B, tìm dự án từ video | Di chuyển thư mục khi dừng ở 40%, kiểm tra mốc đã lưu |
| REQ-019 | FEAT-019 | VERIFIED | HIGH | Giữ trạng thái khi lỗi, tách cache theo giọng, chỉ hủy lượt đã chọn | Dừng, đóng app, đổi giọng, chọn lại và tiếp tục |
| REQ-020 | FEAT-020 | VERIFIED | HIGH | Chỉ một job chạy, cho thêm dự án, retry, skip và phục hồi hàng đợi | tests/test_queue303_store.py và test_queue304.py, thử hai cửa sổ |
| REQ-021 | FEAT-021 | VERIFIED | HIGH | Tạo MP3 rồi MP4 từ transcript, có thể dịch, không tự chạy lại OCR | Kiểm tra mode mp4, translate310, dub310 với và không có TXT |
| REQ-022 | FEAT-022 | VERIFIED | HIGH | Giữ mặc định đã lưu, chọn OCR, duyệt, tạo giọng và xuất | Lưu đa khung, trộn 30%, mở lại và so job thực tế |
| REQ-023 | FEAT-023 | VERIFIED | HIGH | Lọc sách, đoạn tối đa 15 chữ, gộp xóa và tiếp tục xuất MP3 | Tạo dự án TXT và nhập tay, dừng giữa câu rồi mở lại |
| REQ-024 | FEAT-024 | VERIFIED | MEDIUM | Cập nhật từ điển dùng chung, báo từ chưa biết, giữ câu Việt Anh | Thử AI, từ mới và câu hỗn hợp, xuất TXT rồi khôi phục |
| REQ-025 | FEAT-025 | VERIFIED | MEDIUM | Cắt đoạn, sắp thứ tự và ghép video tương thích | Ghép hai clip lệch FPS, kiểm tra kết quả bằng FFprobe |
| REQ-026 | FEAT-026 | VERIFIED | MEDIUM | Báo CPU, RAM, chọn số worker theo máy, giữ tùy chỉnh | Thử RAM khả dụng thấp và đối chiếu trước sau khi áp dụng |
| REQ-027 | FEAT-027 | VERIFIED | HIGH | Chỉ dọn đầu ra đã chọn, bảo vệ input và dự án dở | Thử trong thư mục tạm, so hash input và cache chưa xong |
| REQ-028 | FEAT-028 | VERIFIED | MEDIUM | Chuyển Việt/Anh, sáng/tối, cuộn không làm đổi giá trị | Cuộn qua combobox và số, đổi ngôn ngữ và mở lại |
| REQ-029 | FEAT-029 | VERIFIED | MEDIUM | Tìm, tải, chọn model và báo lỗi thiếu tài nguyên | Kiểm tra model đang có, đường dẫn thiếu và hủy tải |
| REQ-030 | FEAT-030 | VERIFIED | HIGH | Dựng Full từ nền đã xác minh và updater có rollback | Dựng và chạy test mô phỏng, sau đó thử máy Windows sạch |
| REQ-031 | FEAT-031 | DEPRECATED | MEDIUM | Gỡ tải Drive khỏi giao diện và cài đặt theo yêu cầu, vẫn cho nhập VTT | Kiểm tra không có nút upload hoặc job tự tải |
| REQ-032 | FEAT-032 | INFERRED | HIGH | Giữ tương thích tên mode cũ và nhật ký lần chạy | Mở DB thử của phiên bản trước, xác nhận không mất bản ghi |
| REQ-033 | FEAT-033 | INFERRED | HIGH | Đánh giá khung nhiều mã rời, số và ký hiệu trước khi đọc | Kiểm tra năm dòng đầu tập 13 và đối chứng mã sản phẩm, phần trăm |
| REQ-034 | FEAT-034 | UNVERIFIED | MEDIUM | Chưa có xác nhận cần tự lấy nội dung URL thay cho nhập tệp hoặc dán | Kiểm tra phạm vi nhập trong README, không tự động tải URL |
| REQ-035 | FEAT-035 | VERIFIED | MEDIUM | Cộng thời gian chạy của các lượt, không tính lúc tạm dừng | tests/test_queue_flow.py |
| REQ-036 | FEAT-036 | INFERRED | MEDIUM | Mỗi lượt giọng đã xong thêm đúng một lượt MP4, không tạo lại giọng | tests/test_queue_flow.py |
| REQ-037 | FEAT-037 | VERIFIED | MEDIUM | Báo tên tệp FFmpeg hoặc model còn thiếu khi mở app | tests/test_desktop.py |

### Phê duyệt 3.1.5

REQ-004 và REQ-033 · Giữ câu đa nghĩa khi thiếu căn cứ, tách hàng nghi nhiễu để duyệt, giữ bản gốc và hoàn tác. Không thay chính sách của lượt đã lưu. Kiểm tra bằng tests/test_feature_contracts.py và thử lưu, hoàn tác, mở lại trên bản sao Windows.


REQ-004 · 3.1.6 · Với lượt đa khung mới có Thanh lọc, lọc xong trước khi lên lịch đọc lại. Không làm mất câu nghi thiếu dòng.


3.1.7 · REQ-004, REQ-006, REQ-007, REQ-013, REQ-023. SRT hiển thị liên tục, không ghi lại ID gốc. Bảo toàn mốc khi đánh số. Gộp nhóm OCR phải hoàn tác được, gợi ý cần duyệt. Phân biệt tìm, thay một lần và thay hàng loạt.

3.1.8 · REQ-007/008 · Chọn định dạng trước khi nhập hoặc dán. Tách nạp bảng khỏi sửa lời. Không dò sang loại khác khi lỗi.

3.1.10 · Yêu cầu ngày 23/12/2026. REQ-004: gom câu trùng trong 5 giây kể cả khi có nhiễu xen giữa, không đủ chắc chắn thì giữ và đánh dấu duyệt. REQ-006: tìm tách khỏi thay, ô thay trống không xóa chữ, báo dòng bị bộ lọc ẩn, bỏ nút Khôi phục Timeline và hộp lọc OCR khỏi hàng công cụ.

3.1.11 · Yêu cầu ngày 23/12/2026. REQ-006: cho thay bằng chuỗi rỗng và khoảng trắng, thay cho quy tắc "ô thay trống không xóa chữ" của 3.1.10. Vẫn giữ: không xóa âm thầm, không làm trống cả câu. REQ-004: Xem trước thanh lọc sắp xếp được để tìm dòng cần duyệt.

3.1.12 · Yêu cầu ngày 23/12/2026. REQ-006: thay thế chỉ tác động cụm từ đang tìm; chỉ khi câu không còn chữ mới xóa dòng, có hỏi lại.
