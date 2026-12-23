# Video Dubber Pro · Kiến trúc và phạm vi audit

[Kho GitHub](https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI) riêng tư. Nhánh mặc định main, HEAD khi bắt đầu 14e8a560498a5d5e81dc971ab4d9eb29040754b7. Chỉ thấy main trước khi tạo audit/full-project-recovery. Kho mã dùng Python 3.12, PySide6, SQLite, FFmpeg, OCR và TTS cục bộ. requirements.txt ghim phiên bản chính. NSIS đóng gói trên Windows, updater delta dùng Python, C và GCC trên Linux x64. pytest và unittest cùng tồn tại.

## Luồng thực thi

- main.py khởi tạo Qt. app/dashboard30.py quản lý dự án và hàng đợi. core/queue30.py dùng SQLite WAL, BEGIN IMMEDIATE và chỉ mục exclusive_run cho một job chạy. app/runner30.py xử lý nền. Bảng jobs và events cùng khai báo schema tại 852f0bf3 và 14e8a560. Giữ tên mode cũ, JSON config, marker và các trạng thái.
- app/workspace.py quản lý dự án, core/portable16.py chuyển vị trí tệp. app/resume13.py và app/process15.py giữ điểm tiếp tục. Cache giọng thuộc phiên bản cấu hình. Không thay hàng loạt đường dẫn khi mở dự án cũ.
- app/subtitle_ocr_tab.py quét vùng. app/subtitle_editor_tab.py chuyển sang app/cleaning302_ui.py rồi app/review33.py. app/main_window.py gọi trước và sau AI. core/cleaning302.py tạo quyết định theo nhóm và ghi báo cáo. revision314 chọn core/restore314.py cho chế độ phù hợp. Bản gốc, nhóm, best, flags và thời gian là giao diện giữa bộ lọc và bảng duyệt. Bỏ dấu chọn phải khôi phục toàn nhóm.
- app/import310.py đọc TXT/SRT/VTT hoặc văn bản dán. app/translate_dialog.py và core/translate.py chọn dịch. Không lưu khóa trong snapshot phát hành. app/voice_studio_tab.py chuyển cấu hình sang tts/tts_cache.py và tts/voice_manager.py. core/audio_sync.py căn lời, core/audio_mixer.py và core/video_exporter.py xuất video. app/book_tab.py và core/reader28.py dùng lại giọng cho sách.
- packaging/assemble_from_full.py lấy runtime nền đã xác minh. Không có model nhị phân trong Git. Phân biệt lỗi môi trường không có model với mất tính năng. Xem README để dựng bộ cài.

## Giới hạn bằng chứng

Phiên làm việc bắt đầu bằng bản ZIP 3.1.4 ngoài Git. Tạo thư mục riêng và kiểm tra trạng thái sạch trong bản sao cục bộ, không chạm thư mục người dùng. Đã đối chiếu SHA blob 15 tệp chính gồm AGENTS, README, requirements, main, UI, bộ lọc, queue và test với GitHub. Không coi lịch sử Git cục bộ tạm là lịch sử upstream. GitHub search trả về 8 commit, compare từ 521c5474 đến 14e8a560 cho 7 commit tiếp theo. Bảy cặp liền nhau đều cách nhau một commit. Xem HISTORY.md. Không thấy issues, PR hay lượt Actions tại HEAD khi bắt đầu. GitHub connector không liệt kê được tags, Releases và rulesets. Chưa xác nhận sự hiện diện hay vắng mặt của chúng. Chỉ dùng hội thoại được cung cấp và các bản lưu có thể đọc. Không giả định có lịch sử ChatGPT khác.


3.1.6 · Hai đường gọi scan truyền bộ lọc trước đối chiếu từ cleaning302.frame_filter. Chỉ snapshot có preverify316 dùng thứ tự mới. checkpoint luôn chứa dòng thô. Trước khi đối chiếu, ghi báo cáo ocr hoặc before-ai. Dùng lại danh sách quyết định cho AI, không chạy lại bộ lọc trước AI lần hai.


3.1.7 · ID gốc ở Qt.UserRole + 1, danh sách nguồn ở + 2, khóa BO ở UserRole. Dự án có metadata theo checksum. Xuất SRT bằng sequential=True. Snapshot pairs317 bật bổ sung sau restore314, trước đối chiếu video trong lượt 3.1.6 mới.

3.1.8 · app/import310.py tách chọn loại, chuẩn bị và áp dụng. core/transcript310.py nhận mode cố định từ UI. core/subtitle_manager.py tách vai khỏi lời trong khối SRT/TXT. Bộ dò chỉ phục vụ lời gọi cũ.

Chưa phát hành · core/pool.py giới hạn tiến trình FFmpeg song song; core/health.py kiểm thành phần thiếu khi mở app.

3.1.10 · snapshot314 thêm khóa group3110. Khi có khóa này, restore314 chỉ sửa chữ và bỏ nhiễu, rồi core/duplicates3110.consolidate gom nhóm một lần. Không có khóa thì chạy như 3.1.9. Điểm giống = 2*M/T của difflib trên các từ đã chuẩn NFC, chữ thường; từ 70% là ứng viên, chỉ gộp khi có thêm bằng chứng cùng lượt thoại. Editor.save_rows3110 là đường lưu chung của Tìm và thay thế và Xem trước thanh lọc: ghi được thì thêm một bước hoàn tác, ghi lỗi thì trả lại nguyên trạng. Auto và FIFO không chờ hộp thoại; dòng nghi ngờ nằm trong Cleaning/*-review.txt.
