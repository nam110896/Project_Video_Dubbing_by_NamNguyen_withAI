# Video Dubber Pro 3.0.0 | Hướng dẫn dùng hàng đợi

## Cập nhật từ 2.2.35

1. Tạm dừng các tác vụ, đợi lưu xong và đóng mọi cửa sổ Video Dubber. Sao lưu thư mục dự án quan trọng, kể cả file nguồn nằm ngoài dự án.
2. Chạy VietnameseSubtitleAIDubberPro_Update_3.0.0.exe trên Windows 10/11 x64 với tài khoản đang cài app. Gói này cần bản cài sẵn và SQLite đi kèm. Trình cập nhật kiểm tra phiên bản và các tệp runtime trước khi chép mã.
3. Mở app bằng shortcut cũ. Dashboard là màn hình đầu tiên. Nếu muốn xem lại toàn bộ tab kiểu cũ, tạo bản sao shortcut và thêm khoảng trắng cùng tham số `--classic` sau dấu ngoặc kép cuối đường dẫn đích. Chỉ mở một giao diện tại một thời điểm.
4. Mở dự án cũ bằng **Mở dự án**. Đối với phim, chọn đúng thư mục trong Projects hoặc bản portable. Đối với sách, chọn thư mục có book.json. App không tự đưa tất cả dự án cũ vào Queue.

## Bắt đầu với một phim

- Chọn **Create Project → Video Dubbing → Mở video**. Kiểm tra vùng OCR và watermark. Chỉnh Cài đặt, Giọng AI, Trộn âm và Xuất. Lưu dự án giữ cấu hình riêng, còn Lưu cài đặt trong tab Cài đặt cập nhật cả cấu hình mặc định.
- Chọn chế độ ở đầu cửa sổ rồi bấm **Add to Queue**. Dùng **Run now** để chạy riêng một lượt khi FIFO đang nghỉ.
- **Auto Process** chạy đúng các bước đã bật trong Cài đặt. Bật bước tạo giọng và xuất MP4 nếu muốn nhận phim thay vì dừng ở Biên tập.
- **OCR → TXT** quét và thanh lọc. **OCR + AI → TXT** bật bước AI và dừng trước khi tạo tiếng. **Voice → MP3** và **Voice → MP4** dùng bảng thoại đã có. **Export MP4** dùng bản đọc đã chọn hoặc dữ liệu giọng đã có. Nếu cần xác nhận bản đọc khác bảng, hãy mở và xử lý thủ công.
- **Resume** trong danh sách chế độ lấy lượt dở đang chọn bên dưới cửa sổ dự án. Dùng cho OCR, Auto, tạo giọng và xuất phim. Các bước khác có thể tiếp tục trong cửa sổ chỉnh sửa như phiên bản trước.

## Nhiều phim

Chọn **Cài đặt**, chỉnh mặc định, bấm **Lưu cài đặt** và về Dashboard. Bấm **Tạo hàng loạt**, chọn nhiều video bằng Ctrl hoặc Shift và chọn chế độ chung. Kiểm tra danh sách và xác nhận. EP 2 xếp trước EP 10. Mỗi mục có thư mục riêng được tạo khi mở sửa hoặc chạy lần đầu. Thêm cùng video nhiều lần bằng chế độ này để thử nhiều cấu hình độc lập.

**Edit** mở một dự án. **Save to Queue** cập nhật lượt chờ. Nếu muốn tiếp tục một lượt đang dở không thay đổi cấu hình, dùng **Resume** trên Dashboard. **Nhân bản cấu hình** lấy thông số phim để tạo một lượt quét mới cho video khác. Thao tác này không sao chép bảng thoại và tệp âm thanh. Áp dụng mặc định chỉ cập nhật video chờ chưa có checkpoint.

## Sách

Chọn **Create Project → Book Reading**, nhập tệp TXT hoặc dán nội dung. Dùng Lọc văn bản nếu cần, bấm Process Transcript rồi kiểm tra các đoạn. Chọn giọng trong Giọng AI. Bấm **Add to Queue**. Thư mục sách giữ transcript.txt và bản đọc. Nếu thay đổi nội dung, hãy phân đoạn lại và lưu lượt chờ. Nếu chỉ tạm dừng, dùng Resume để tận dụng các đoạn đã tạo.

## Điều khiển FIFO

| Thao tác | Ý nghĩa |
| --- | --- |
| Run FIFO | Chạy tuần tự những lượt đang chờ. Có thể chỉnh một dự án khác khi đang chạy. |
| ↑ / ↓ hoặc kéo dòng | Đổi thứ tự các lượt tiếp theo. |
| Tạm dừng | Yêu cầu lưu điểm dừng và ngừng lấy lượt tiếp theo. Chờ trạng thái Tạm dừng trước khi tắt máy. |
| Resume | Đưa lượt tạm dừng hoặc lỗi đã chọn vào hàng chờ rồi chạy FIFO theo thứ tự. |
| Skip | Tạm dừng lượt hiện tại và chuyển tiếp. |
| Stop after current | Hoàn thành lượt hiện tại rồi ngừng lấy việc mới. |
| Cancel | Hủy lượt đã chọn sau xác nhận, giữ tệp dự án và nguồn. |
| Remove / Clear completed | Gỡ khỏi danh sách. Không xóa thư mục dự án. |
| Chi tiết / Retry failed | Xem lỗi, sửa nguyên nhân rồi đưa các lượt lỗi vào hàng chờ. |
| Thư mục / Xuất báo cáo TXT | Xem kết quả hoặc lưu báo cáo các lượt hiện có. |

Mỗi máy chạy một tác vụ nặng. Có thể mở một cửa sổ sửa trong khi FIFO chạy. Nếu dự án sắp tới đang mở sửa, lưu rồi đóng cửa sổ để tiếp tục. Thanh Queue là trung bình phần trăm các lượt, không phải dự báo theo thời lượng. Lượt lỗi vẫn được tính trong danh sách.

## Dữ liệu và phục hồi

- Hàng đợi trên máy nằm tại `%LOCALAPPDATA%\VietDubPro\Studio21\Queue\queue.db`. Báo cáo tự động gần nhất là Queue_report.txt trong cùng thư mục. Báo cáo có thể chứa đường dẫn và tên phim cá nhân.
- Trong **Cài đặt → Hàng đợi**, có thể bật hoặc tắt chuyển tiếp sau lỗi, tự chạy lượt chờ khi mở app và báo cáo tự động. Mặc định tự chạy khi mở app tắt. Lượt đang chạy bị ngắt đột ngột chuyển sang Tạm dừng khi mở lại sau khi tiến trình cũ đã thoát.
- Muốn chuyển máy, tạo thư mục dự án portable khi phim còn mở, tạm dừng và sao chép trọn thư mục. Trên máy mới mở thư mục và thêm lại lượt Resume. Queue là dữ liệu riêng từng máy.
- Đóng Dashboard trong lúc chạy sẽ yêu cầu tạm dừng. Phải giữ ứng dụng và máy tính hoạt động nếu muốn chạy qua đêm.
- Model thiếu, tệp mất hoặc yêu cầu xác nhận dịch vụ được báo trong Chi tiết. Dùng Edit để xử lý thủ công những bước cần xác nhận. Không tự chấp nhận dịch vụ tính phí. Tệp đầu ra được giữ lại khi dọn cache.
- Phiên bản này chưa phân phối tác vụ qua mạng. Không mở song song app cũ, chế độ classic và Dashboard trên cùng dữ liệu.

## Kiểm thử từ source

Mã nguồn không chứa runtime và các model lớn. Xem README.md. Dùng thư mục dữ liệu thử nghiệm trống và hồ sơ Qt riêng khi chạy pytest. Bộ tests/test_queue30.py dùng tiến trình con chạy main.py, yêu cầu FFmpeg, model OCR và giọng cục bộ. Không chạy pytest trên dữ liệu sản xuất.
