> Quy trình hiện hành cho những lần nâng cấp sau nằm ở [UPDATE_PLAN.md](UPDATE_PLAN.md). Tài liệu dưới đây ghi lại lần phục hồi 3.1.5.

# Kế hoạch bảo toàn tính năng

Mốc kiểm tra ngày 23/12/2026 là [14e8a560](https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI/commit/14e8a560498a5d5e81dc971ab4d9eb29040754b7) trên main. Làm việc ở audit/full-project-recovery. [Prompt nguyên văn](AUDIT_PROMPT.txt).

## Phạm vi và thứ tự

1. Chốt đầu nhánh, so mã nguồn theo Git blob, kiểm kê các commit, nhánh, tài liệu và quyết định gỡ tính năng. Xem [bằng chứng](HISTORY.md).
2. Đối chiếu [yêu cầu](PROJECT_REQUIREMENTS.md) với [chức năng](FEATURE_INVENTORY.md). Tách lỗi xác nhận, nghi vấn và các quyết định chủ động trong [báo cáo](REGRESSION_REPORT.md).
3. Bổ sung kiểm tra mối liên hệ giữa tài liệu, điểm gọi của bộ lọc, tuyến FIFO, dữ liệu lưu dở, cấu hình cài đặt và các mẫu OCR. Chạy lại bằng [ma trận kiểm thử](TEST_MATRIX.md).
4. Xin duyệt trước khi đổi hành vi. Triển khai riêng từng sửa đổi đã duyệt. Không ép dự án cũ đổi bộ quy tắc, không tự chạy lại OCR hay tạo lại giọng.
5. Đối chiếu kết quả, build thử và mở pull request. Chặn hợp nhất khi mất dữ liệu, sai nghĩa nghiêm trọng hoặc chưa có bằng chứng cần thiết. Không tự merge.

## Ưu tiên

| Mức | Mã | Thao tác | Điều kiện nghiệm thu |
|---|---|---|---|
| P0 | R01 | Hạn chế thay cụm đa nghĩa khi thiếu ngữ cảnh. Giữ nguyên câu và cho duyệt khi không chắc. | Giữ “Con gói quà tặng mẹ.” và “Bà nãy giờ đi đâu vậy?”. Vẫn sửa các biến thể OCR đã xác nhận. |
| P1 | R02 | Nhận diện chuỗi OCR dày ký hiệu và số rời. Đề xuất rà soát riêng, không xóa hàng loạt. | Cả năm hàng đầu tập 13 được nhận biết, không đánh dấu nhầm ngày, giá, phần trăm hoặc mã hợp lệ trong bộ đối chứng. |
| P1 | R03 | Kiểm thử cả khi có và thiếu viet_rank.json. Ghi rõ điều kiện chạy và cảnh báo trước khi dựa vào kết quả. | Thống kê riêng từng môi trường, không suy từ số dòng sang độ chính xác. |
| P1 | R04 | Giữ snapshot cũ để resume. Đối chiếu đường chạy mới trên bản sao. | Không thay cấu hình lượt cũ, project mới dùng revision314. |
| P2 | R05 | Đồng bộ README với UI và dữ liệu, thêm kiểm tra tài liệu. | Phân biệt số quy tắc tổng với số tự áp dụng. Không phục hồi Drive Connection. |

## Quay lui

Trước thử nghiệm trên Windows, dừng job, đóng app và sao lưu cả thư mục dự án, Queue, Dictionary cùng file transcript gốc. Thử trên bản sao. Khi chưa merge chỉ cần tiếp tục dùng main tại mốc trên. Nếu đã merge, tạo nhánh revert từ main hiện hành và revert commit tích hợp qua PR. Không reset dữ liệu hay viết lại lịch sử. Quay lui Git không tự hoàn tác transcript đã lưu.

## Sau khi duyệt

R01 và R02 được duyệt và triển khai ở 3.1.5. R03 chỉ đo đối chứng. R04 giữ tương thích. R05 cập nhật tài liệu. Xem [kết quả](REGRESSION_REPORT.md) và [bước kiểm tra Windows còn lại](TEST_MATRIX.md). Để quay lui bản thử đã cài, đóng app và phục hồi thư mục cài đặt 3.1.4 từ bản sao trước khi thử. Luôn sao lưu dữ liệu mới riêng trước khi phục hồi dự án.
