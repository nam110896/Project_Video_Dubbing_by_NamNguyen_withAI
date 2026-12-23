# Lịch sử thay đổi

| Mốc | Thay đổi có bằng chứng |
|---|---|
| 521c5474 | README ban đầu mô tả bản 2.2.25, OCR, dịch, giọng, Drive, bộ nhớ và MP4. |
| 0852fa8f | Đưa mã Windows, bộ lọc cục bộ, hướng dẫn và công cụ đóng gói vào Git. |
| 680f10fb | Ưu tiên Full Setup cho máy mới. |
| 5d7fff87 | Bản 2.2.30 bổ sung sách nói và từ điển dùng chung. |
| dd4b17fe | Bản 2.2.32 có kiểm tra MP3, dự án sách và bỏ tab Drive. |
| 852f0bf3 | Bản 3.0.2 đưa vào hàng đợi, OCR đa dòng và bộ quy tắc có học. |
| 2f5ae9e0 | Hợp nhất tài liệu và hướng dẫn chuẩn bị runtime. |
| 14e8a560 | Bản 3.1.4 gom các cập nhật nhập transcript, dịch, giọng Anh, tuyến queue mới và Thanh lọc. |
| Nhánh audit | Lưu prompt, kế hoạch, lịch sử theo tệp, yêu cầu, kiểm thử hồi quy và quy tắc duy trì. Chưa phát hành phiên bản Windows mới. |
| 3.1.5 thử nghiệm | R01 và R02 thêm kiểm tra ngữ cảnh, bộ lọc duyệt mới và bảo vệ khi AI đề xuất thay câu. Giữ snapshot cũ, hoàn tác và các tuyến hàng đợi. Không gỡ tính năng. |


3.1.6 · Đưa Thanh lọc lên trước bước đối chiếu đa khung. Giữ dữ liệu thô, các cờ duyệt, mốc đầu và tác vụ cũ.

3.1.6 · Thêm hướng dẫn nâng cấp, mẫu PR, kiểm tra ID và phát hiện mất bài kiểm thử so với nhánh gốc. Giữ nguyên prompt kiểm kê lịch sử.


3.1.7 · STT và SRT liên tục, số dòng hiện/tổng, tìm theo vị trí và thay theo phạm vi. Gỡ các nút thừa theo yêu cầu ở Biên tập và Đọc chữ. Chuyển cấu hình tiếng Anh của sách sang Thử giọng. Thêm đối chiếu nhóm OCR và gợi ý có duyệt.

3.1.8 · Biên tập tách bảy cách nhập tệp và dán. SRT đưa [Vai A/B/C] vào cột Vai. Chọn lại loại khi sai, không tự chuyển sang sửa bảng.

Chưa phát hành · Bộ đệm căn tốc độ thoại theo nội dung âm thanh. Trước đây, tạo lại giọng cho một câu vẫn có thể ghép bản .fit.wav cũ khi mốc và tốc độ không đổi.

## Chưa phát hành — tối ưu pipeline (Phase 2)

- Giọng đọc im lặng hoàn toàn cho câu có chữ/số nay bị coi là lỗi, không được lưu cache.
- Sau khi ghép, báo số câu đọc lấn sang câu kế (không đổi mốc thời gian hay âm thanh).
- Ước tính dung lượng trống tính theo đúng các tệp trung gian được tạo.
- Ghi tệp lỗi không để lại tệp tạm; cài model tách nhạc lỗi giữ nguyên model cũ.

## Chưa phát hành — hiệu năng (Phase 3)

- Tạo bản tăng tốc lời thoại và các đoạn AAC của MP4 nhanh song song, có giới hạn theo cài đặt hiệu suất.
- Giảm một nửa dung lượng gain.wav. Số đo: docs/PERFORMANCE_PHASE3.md.

## Chưa phát hành — quy trình ba bước

- Hàng đợi hiện tổng thời gian chạy (gồm các lần chạy lại, không tính lúc tạm dừng).
- Nút “Giọng đã xong → thêm lượt MP4”: tạo lượt Voice → MP4 từ MP3 và .timing.json đã lưu, không tạo giọng lại.
- Máy được Auto xếp Low Memory chạy tối đa 2 tiến trình FFmpeg song song.

## Chưa phát hành — trải nghiệm Windows (Phase 4)

- Lúc mở app, báo tên tệp bị thiếu (FFmpeg, model trong manifest, VieNeu Nano).
- Thư mục xuất đã chọn được dùng cho dự án mới; hồ sơ cấu hình đã lưu vẫn được ưu tiên.
- Mở dự án nhanh hơn (không đặt lại stylesheet trùng); danh sách giọng VieNeu chỉ đọc một lần.
- Lỗi thiếu thư viện có thông báo tiếng Việt; events.log ghi tên tệp và số dòng nơi lỗi, không ghi nội dung.
- Lưu ý khi đóng gói bản cập nhật: có hai module mới core/pool.py và core/health.py.

## Chưa phát hành — bảo toàn chức năng (Phase 5)

- Thêm phân loại cho FEAT-001..037 trong FEATURE_INVENTORY và hồ sơ PHASE5_BASELINE.
- Thêm test_baseline_ui (không mất tab, nút, chế độ hàng đợi so với 3.1.8) và test_narration_guard (FEAT-017).
- Không gỡ chức năng, không đổi mã ứng dụng trong bước này.

## Chưa phát hành — kiểm thử tự động (Phase 6)

- Thêm bộ test_qa_* (12 nhóm), cấu hình Ruff, mypy, pip-audit, workflow Quality. Sửa workflow cũ để cài PySide6. Không đổi mã ứng dụng. Xem QA_REPORT.md.

## Chưa phát hành — triển khai có kiểm soát (Phase 7)

- Script cập nhật chép thêm `core/pool.py` và `core/health.py`; có test chặn việc bỏ sót module mới.
- Thêm `docs/BACKLOG.md`.
- 3.1.9: tăng số phiên bản và thêm bản cập nhật từ 3.1.8 (`packaging/build_update_319.py`); thay cho việc sửa script 3.1.8.

## 3.1.10 — Thanh lọc, Tìm và thay thế, Biên tập

- Thanh lọc: một lượt cửa sổ trượt 5 giây (core/duplicates3110.py) thay cho hai bước gộp cũ ở tác vụ mới. Đi qua được nhiễu đã xác nhận; dừng ở lời thoại khác, đổi vai, BO khóa và mốc khóa. Tác vụ đã lưu trước 3.1.10 giữ cách cũ (không có khóa group3110).
- Không còn tự gộp hai câu chỉ khác một từ đều đúng chính tả (gà / gái). Các cặp này chuyển sang cần duyệt.
- Thêm nhận biết quảng cáo và tiêu đề lặp ở nhiều cảnh. Chỉ quảng cáo lặp từ 3 cảnh mới bị bỏ; còn lại chỉ đánh dấu.
- Xem trước: trạng thái Cần duyệt, điểm giống, khoảng thời gian, lý do, nút Tích / bỏ tích nhiều dòng.
- Tìm và thay thế: thêm Tìm trước, Thay tất cả trong phạm vi, Xóa cụm từ; theo ID; làm mới khi dữ liệu đổi; lưu lỗi thì trả lại bảng, trạng thái và lịch sử hoàn tác.
- Biên tập: bỏ nút Khôi phục Timeline, hộp Tất cả OCR và ô phần trăm theo yêu cầu. Bộ lọc OCR chuyển vào menu tiêu đề cột và luôn được báo cạnh số dòng.
- Hộp thoại ở giao diện tối có nền tối. Nút Hủy tiếng Anh ghi đúng Cancel thay vì Reset.
- Phụ thuộc: sentencepiece 0.2.1 (PYSEC-2026-1909). Pillow chưa có bản sửa CVE-2026-137940; app không gọi ImageMath nên CI bỏ qua riêng mã này, có test canh.

## 3.1.11 — Thay bằng khoảng trắng hoặc để trống, sắp xếp Xem trước thanh lọc

- Tìm và thay thế: ô thay để trống xóa cụm từ, ô thay chỉ có dấu cách thay bằng một khoảng trắng. Không để lại hai dấu cách liền nhau. Xóa nhiều dòng phải xác nhận; câu sẽ trống được giữ nguyên và ghi rõ; vẫn hoàn tác được. Thay cho quy tắc 3.1.10 (khóa nút khi ô thay trống) theo yêu cầu của Nam ngày 23/12/2026.
- Cặp TXT không có vế phải vẫn chỉ được áp dụng qua Xóa cụm từ.
- Xem trước thanh lọc: nhấp tiêu đề cột để sắp xếp theo Áp dụng, STT, Bắt đầu, Vai, OCR, Điểm giống. Cột Áp dụng đưa dòng cần duyệt lên đầu, in đậm; dòng ghi chú có số dòng cần duyệt. Kết quả lưu luôn theo thời gian.

## 3.1.12 — Thay bằng ô trống chỉ bỏ cụm từ

- Ô thay để trống chỉ bỏ cụm từ đang tìm. Dấu câu và dấu cách bị thừa ngay chỗ vừa bỏ cũng được dọn: "Đi hầu hạ phi tần khác. ngoài Ngọc Diệp…" còn "ngoài Ngọc Diệp…".
- Chỉ xóa dòng khi câu không còn chữ nào. Bản xem trước ghi rõ, app hỏi lại, có thể hoàn tác. Không xóa hết mọi dòng của transcript. Thay cho quy tắc 3.1.11 (giữ nguyên câu sẽ trống) theo yêu cầu của Nam ngày 23/12/2026.
- Không còn hỏi lại khi chỉ bỏ cụm từ. Nút Xóa cụm từ… chỉ hiện khi dùng danh sách TXT.
