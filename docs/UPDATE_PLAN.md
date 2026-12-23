# Quy trình nâng cấp từng phiên bản

[Prompt dùng lại](UPDATE_PROMPT.md) · [Yêu cầu](PROJECT_REQUIREMENTS.md) · [Tính năng](FEATURE_INVENTORY.md) · [Kiến trúc](ARCHITECTURE.md) · [Ma trận kiểm thử](TEST_MATRIX.md) · [Lỗi đã gặp](REGRESSION_REPORT.md)

## 1. Chốt bản nền và lập kế hoạch

1. Kiểm tra nhánh, SHA, thay đổi chưa commit và phiên bản trong core/properties17.py. So sánh main, bản người dùng cài và gói chưa merge. Không dùng ZIP cũ ghi đè main. Tạo nhánh từ đúng SHA và giữ công việc dang dở.
2. Đọc các tài liệu trên cùng CHANGELOG.md. Tìm theo FEAT, REQ, hàm gọi, thiết lập, nơi lưu, nhánh dự phòng và kiểm thử. Khi có mâu thuẫn, truy theo git log -S hoặc git log --follow. Ghi rõ yêu cầu đã xác minh, suy luận và quyết định đã ngừng.
3. Viết kế hoạch theo mẫu PR. Với mỗi thay đổi, ghi đầu vào, kết quả hiện có, kết quả mong đợi, hành vi bắt buộc giữ và cách đo. Nếu cần bỏ hoặc đổi nghĩa một tính năng ngoài yêu cầu, dừng phần đó để xin duyệt.

## 2. Bảo vệ dữ liệu trước khi sửa

- Sao lưu dự án, trạng thái FIFO, cấu hình, thư mục từ điển và transcript trước khi thử trên dữ liệu thật. Dừng tác vụ ghi trước khi chép cơ sở dữ liệu. Chỉ làm thử trên bản sao, không gửi dữ liệu riêng lên Git.
- Đọc được dữ liệu cũ. Thêm trường mới có giá trị dự phòng cho bản cũ. Nếu cần chuyển đổi, ghi sang tệp tạm, xác thực rồi thay thế nguyên tử. Thử chạy chuyển đổi hai lần và mô phỏng mất điện. Không ghi đè bản gốc duy nhất.
- Giữ tùy chọn lúc tạo tác vụ. Lỗi, đóng app và tạm dừng vẫn tiếp tục được. Hủy theo lựa chọn của người dùng. Đổi giọng tạo nhánh dữ liệu riêng. Dọn dẹp chỉ tác động tệp đầu ra được chọn, bảo vệ đầu vào và tác vụ chưa hoàn tất.
- Không ghi khóa API vào log, báo cáo, ảnh, cấu hình di động hoặc gói phát hành. Không tự chuyển từ AI cục bộ sang dịch vụ trả phí.

## 3. Thử trước và sau khi sửa

Chạy bộ kiểm tra của bản nền. Tạo ví dụ nhỏ làm lộ lỗi, chứng minh nó thất bại trước khi sửa và đạt sau khi sửa. Thêm trường hợp đối chứng để ngăn sửa quá tay. Với tính năng mới, thêm dòng có mã mới vào cả ba bảng. Giữ mã cũ ngay cả khi đã ngừng. Thêm test mới vào scripts/check_features.py nếu chưa nằm trong bộ chạy.

| Khi sửa | Bắt buộc đối chiếu |
|---|---|
| OCR và Thanh lọc | Đọc thủ công, Auto, FIFO, lọc bật/tắt, câu hai dòng, tên riêng, số, phủ định, mốc đầu, hoàn tác, checkpoint cũ |
| Biên tập và dịch | TXT/SRT/VTT, ID, vai, tên tệp, đổi ngôn ngữ, dữ liệu lỗi, khóa được che |
| Giọng, sách, trộn và xuất | Đổi giọng rồi quay lại, tốc độ tối đa 1,35 theo cấu hình, giới hạn 15 chữ ở sách, MP4 nhanh/thường, âm gốc 0/30/100%, thiếu model |
| Dự án và hàng đợi | Thêm dự án khi FIFO chạy, dừng giữa bước, đóng/mở, chuyển máy, tiếp tục, hủy, giữ transcript có sẵn, không chạy lại OCR |
| Giao diện và cài đặt | Việt/Anh, sáng/tối, cuộn không đổi số, mở lại vẫn giữ vùng chữ và vùng tránh, máy ít RAM |

## 4. Kiểm tra tự động

Tại thư mục gốc, sử dụng Python 3.12 và các phụ thuộc trong .github/workflows/feature-preservation.yml. Trước khi sửa, ghi lại SHA của nhánh gốc. Sau khi sửa, thay BASE_SHA bằng SHA đó.

    python scripts/check_preservation.py --base BASE_SHA
    python scripts/check_features.py

Bản ZIP thiếu lịch sử Git có thể chạy lệnh đầu không kèm --base để kiểm tra tính nhất quán nội bộ. Đối chiếu lịch sử vẫn cần Git. CI trên PR dùng SHA nhánh đích. CI báo lỗi khi mất mã, sai liên kết giữa ba bảng, mất bài test cũ hoặc hạ trạng thái đã xác minh. Nếu đổi tên test, giữ test tương thích kiểm tra hành vi cũ. Với thay đổi được duyệt cần thay quy tắc, đưa bằng chứng và cập nhật quy tắc cùng kiểm thử trong PR riêng. Không vô hiệu hóa kiểm tra để lấy kết quả xanh.

## 5. Đóng gói và bàn giao

- Cập nhật phiên bản đồng nhất giữa UI, core, NSIS và updater. Thử nâng từ bản thực tế, cài sai nền, cài dở, app đang chạy, hủy, lỗi ghi và quay lui. Gói cập nhật ghi rõ phiên bản đầu và cuối. Chỉ tạo Full Setup khi được yêu cầu. Nếu đổi runtime hoặc model, kiểm tra lại toàn bộ nền.
- Trên Windows thử cài mới và nâng cấp trên bản sao. Mở một dự án cũ, hoàn thành một job và kiểm tra transcript, MP3, MP4. Báo rõ phần chưa chạy. CI Linux không thay thế thử nghiệm này.
- Cập nhật tài liệu bị ảnh hưởng, ghi nguyên nhân lỗi và test ngăn tái diễn. Dùng mẫu PR, đối chiếu diff và trạng thái CI. Chặn hợp nhất nếu còn lỗi nghiêm trọng hoặc nguy cơ mất dữ liệu. Push nhánh, merge và phát hành là ba thao tác riêng. Không force push.
- Quay lui bằng PR revert từ đầu main hiện tại. Phục hồi bộ cài đúng bản nền và dữ liệu đã sao lưu sau khi giữ riêng mọi thay đổi mới. Revert Git không khôi phục tệp của người dùng.

## Mốc áp dụng 3.1.6

Nền 3.1.5 tại c88652c9. FEAT-003, 004, 019, 020, 022. Lượt đa khung mới có bật lọc chạy OCR → Thanh lọc → đối chiếu → transcript. Snapshot cũ không có preverify316 giữ thứ tự trước. Bằng chứng nằm tại tests/test_frames316.py. Phải thử trên video thật trước khi kết luận độ chính xác thay đổi.
