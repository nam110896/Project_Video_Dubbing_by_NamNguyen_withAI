# Danh mục chức năng

Mốc đầu là phiên bản Git đầu tiên có bằng chứng cho nhóm, các cải tiến sau được liệt kê trong HISTORY. ACTIVE chỉ xác nhận có đường xử lý trong mã. Cột chạy gần nhất chỉ ghi phạm vi có kiểm thử trực tiếp. Dấu ? là chưa xác minh. Đọc cùng PROJECT_REQUIREMENTS và REGRESSION_REPORT.

| ID | Tên và hành vi | Yêu cầu | Phiên bản Git đầu / commit | Chạy gần nhất | Mã liên quan | Phụ thuộc | Trạng thái | Rủi ro | Phục hồi |
|---|---|---|---|---|---|---|---|---|---|
| FEAT-001 | Video và xem trước — Mở video, tua và phát đúng khung | REQ-001 | 2.2.25 · 0852fa8f | ? | app/import_video_tab.py core/video_reader.py | Qt, FFprobe | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-001 trước khi đổi |
| FEAT-002 | OCR vùng chọn — Duy trì vùng chữ, vùng tránh, bỏ đầu cuối và tần suất | REQ-002 | 2.2.25 · 0852fa8f | ? | app/subtitle_ocr_tab.py core/reading_range.py core/watermark.py | OpenCV | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-002 trước khi đổi |
| FEAT-003 | OCR nhiều dòng — Giữ cả hai dòng và đúng thứ tự trong vùng dưới 25% | REQ-003 | 3.0.2 · 852f0bf3 | ? | core/multiline34.py core/foreign35.py | OCR, OpenCV | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-003 trước khi đổi |
| FEAT-004 | Thanh lọc cục bộ — Loại rác và dòng lặp, bảo toàn nghĩa, vai, số và mốc đầu | REQ-004 | 2.2.25 · 0852fa8f | 14e8a560 · Bộ lọc và mốc | core/context315.py core/finishing.py core/smart_cleanup.py core/restore314.py | viet_rank, Python | PARTIALLY_WORKING | HIGH | R01, R02 |
| FEAT-005 | Từ điển học theo dự án — Duyệt quy tắc đã học, sao lưu và giữ cấu hình mỗi lượt | REQ-005 | 3.0.2 · 852f0bf3 | 14e8a560 · Luật, backup | core/cleaning302.py app/cleaning302_ui.py | JSON, XLSX | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-005 trước khi đổi |
| FEAT-006 | Biên tập hàng loạt — Sắp xếp, thay nhiều cụm, gộp, xóa, hoàn tác và xem dòng vàng | REQ-006 | 3.0.2 · 852f0bf3 | ? | app/editor35.py app/review33.py app/subtitle_editor_tab.py | Qt | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-006 trước khi đổi |
| FEAT-007 | TXT, SRT và VietCheck — Nhập xuất văn bản, giữ ID, vai, thời gian và dòng bị bỏ | REQ-007 | 2.2.25 · 0852fa8f | 14e8a560 · SRT | core/subtitle_manager.py core/vietcheck.py app/chat_txt.py | UTF-8 | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-007 trước khi đổi |
| FEAT-008 | Transcript ngoài — Nhập VTT từ Drive hoặc dán YouTube, hiện tên, kiểm tra độ dài và cắt theo offset | REQ-008 | 3.1.4 · 14e8a560 | 14e8a560 · Parser, offset | core/transcript310.py app/import310.py | UTF-8 | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-008 trước khi đổi |
| FEAT-009 | AI rà soát — Kiểm tra theo lô, bảo vệ phủ định và giữ bản gốc khi AI sai | REQ-009 | 2.2.25 · 0852fa8f | ? | core/local_review.py core/builtin_qwen.py core/cleaning302.py | Qwen, Ollama | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-009 trước khi đổi |
| FEAT-010 | Dịch và Translation Lab — Chọn model, ngôn ngữ nguồn đích, so kết quả và giữ timeline | REQ-010 | 2.2.25 · 0852fa8f | 14e8a560 · Tuyến dịch giả lập | app/lab_tab.py app/translate_dialog.py core/translate.py core/offline_nmt.py | CTranslate2, dịch vụ tùy chọn | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-010 trước khi đổi |
| FEAT-011 | Khóa dịch — Nhớ khóa Google theo máy, che khi hiển thị, không lưu trong dự án | REQ-011 | 3.1.4 · 14e8a560 | 14e8a560 · Mock | core/google_modes.py app/translate_dialog.py | Windows | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-011 trước khi đổi |
| FEAT-012 | Giọng và vai — Giữ cấu hình A/B/C, chọn giọng cục bộ hoặc dịch vụ có xác nhận | REQ-012 | 2.2.25 · 0852fa8f | ? | app/voice_studio_tab.py tts/voice_manager.py tts/multi.py | VieNeu, Piper, Edge, Azure, Google, Local API | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-012 trước khi đổi |
| FEAT-013 | Tiếng Anh — Cài Piper, kiểm tra model và nghe mẫu mà không đổi giọng dự án | REQ-013 | 3.1.4 · 14e8a560 | 14e8a560 · Mock | app/english312.py core/english312.py app/options22.py | Piper, HTTPS | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-013 trước khi đổi |
| FEAT-014 | Đồng bộ thoại — Giữ mốc, tốc độ tối đa đã chọn và cho phép chồng khi cần | REQ-014 | 2.2.25 · 0852fa8f | ? | core/audio_sync.py core/auto_timing.py | NumPy, FFmpeg | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-014 trước khi đổi |
| FEAT-015 | Trộn âm — Điều chỉnh gốc, thoại, hiệu ứng và xử lý thiếu model tách nền | REQ-015 | 2.2.25 · 0852fa8f | ? | core/audio_mixer.py app/audio_mixer_tab.py core/separate.py | FFmpeg, ONNX | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-015 trước khi đổi |
| FEAT-016 | MP4 nhanh và thường — Nhanh dùng âm gốc 0–100%, giọng 100%, thường theo cấu hình trộn | REQ-016 | 2.2.25 · 0852fa8f | ? | core/quick24.py core/video_exporter.py app/export_tab.py | FFmpeg | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-016 trước khi đổi |
| FEAT-017 | Kiểm tra MP3 ngoài — Phát hiện sai bảng và yêu cầu quyết định trước khi tiếp tục | REQ-017 | 2.2.32 · dd4b17fe | ? | app/export_tab.py core/quick24.py | FFprobe, timing JSON | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-017 trước khi đổi |
| FEAT-018 | Dự án di động — Mở lại thư mục dự án trên máy B, tìm dự án từ video | REQ-018 | 2.2.25 · 0852fa8f | ? | core/portable16.py core/projects25.py app/workspace.py | Hệ tệp | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-018 trước khi đổi |
| FEAT-019 | Tạm dừng và phục hồi — Giữ trạng thái khi lỗi, tách cache theo giọng, chỉ hủy lượt đã chọn | REQ-019 | 2.2.25 · 0852fa8f | ? | app/resume13.py tts/tts_cache.py app/process15.py | Hệ tệp | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-019 trước khi đổi |
| FEAT-020 | FIFO và nhiều dự án — Chỉ một job chạy, cho thêm dự án, retry, skip và phục hồi hàng đợi | REQ-020 | 3.0.2 · 852f0bf3 | 14e8a560 · SQLite | core/queue30.py app/dashboard30.py app/runner30.py | SQLite WAL, QProcess | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-020 trước khi đổi |
| FEAT-021 | Tuyến transcript có sẵn — Tạo MP3 rồi MP4 từ transcript, có thể dịch, không tự chạy lại OCR | REQ-021 | 3.1.4 · 14e8a560 | 14e8a560 · Tuyến xử lý | app/runner30.py core/queue30.py | SQLite, TTS | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-021 trước khi đổi |
| FEAT-022 | Auto Process — Giữ mặc định đã lưu, chọn OCR, duyệt, tạo giọng và xuất | REQ-022 | 2.2.25 · 0852fa8f | ? | app/main_window.py app/auto27.py app/options22.py | Qt, OCR | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-022 trước khi đổi |
| FEAT-023 | Sách nói — Lọc sách, đoạn tối đa 15 chữ, gộp xóa và tiếp tục xuất MP3 | REQ-023 | 2.2.30 · 5d7fff87 | 14e8a560 · Chia câu | app/book_tab.py core/book27.py core/reader28.py | Piper, FFmpeg | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-023 trước khi đổi |
| FEAT-024 | Phát âm — Cập nhật từ điển dùng chung, báo từ chưa biết, giữ câu Việt Anh | REQ-024 | 2.2.30 · 5d7fff87 | ? | tts/pronunciation.py app/dictionary30.py | UTF-8 | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-024 trước khi đổi |
| FEAT-025 | Cắt và nối — Cắt đoạn, sắp thứ tự và ghép video tương thích | REQ-025 | 2.2.25 · 0852fa8f | ? | app/merger.py core/media21.py core/trim229.py | FFmpeg | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-025 trước khi đổi |
| FEAT-026 | Property và tối ưu — Báo CPU, RAM, chọn số worker theo máy, giữ tùy chỉnh | REQ-026 | 2.2.25 · 0852fa8f | ? | core/properties17.py core/performance18.py app/property_tab.py | Windows, ONNX | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-026 trước khi đổi |
| FEAT-027 | Vệ sinh bộ nhớ — Chỉ dọn đầu ra đã chọn, bảo vệ input và dự án dở | REQ-027 | 2.2.25 · 0852fa8f | ? | app/tools229.py core/local229.py | Hệ tệp | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-027 trước khi đổi |
| FEAT-028 | Giao diện — Chuyển Việt/Anh, sáng/tối, cuộn không làm đổi giá trị | REQ-028 | 2.2.30 · 5d7fff87 | ? | app/appearance28.py app/widgets.py | Qt | UNKNOWN | MEDIUM | Giữ hợp đồng và chạy FEAT-028 trước khi đổi |
| FEAT-029 | Cài AI — Tìm, tải, chọn model và báo lỗi thiếu tài nguyên | REQ-029 | 2.2.25 · 0852fa8f | ? | app/ai_manager.py app/ai_setup.py core/ai_inventory.py | Hệ tệp, mạng tùy chọn | ACTIVE | MEDIUM | Giữ hợp đồng và chạy FEAT-029 trước khi đổi |
| FEAT-030 | Windows setup — Dựng Full từ nền đã xác minh và updater có rollback | REQ-030 | 2.2.25 · 0852fa8f | 14e8a560 · Mô phỏng updater | packaging/assemble_from_full.py packaging/delta314/build.py | NSIS, 7-Zip, GCC | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-030 trước khi đổi |
| FEAT-031 | Drive Connection — Gỡ tải Drive khỏi giao diện và cài đặt theo yêu cầu, vẫn cho nhập VTT | REQ-031 | 2.2.25 · 0852fa8f | ? | app/tools229.py core/drive229.py core/link28.py | Mã cũ không kích hoạt | DEPRECATED | MEDIUM | Giữ trạng thái gỡ |
| FEAT-032 | Lịch sử hàng đợi — Giữ tương thích tên mode cũ và nhật ký lần chạy | REQ-032 | 3.0.2 · 852f0bf3 | ? | core/queue30.py app/runner30.py | SQLite | ACTIVE | HIGH | Giữ hợp đồng và chạy FEAT-032 trước khi đổi |
| FEAT-033 | Phát hiện OCR nhiễu dày — Đánh giá khung nhiều mã rời, số và ký hiệu trước khi đọc | REQ-033 | 3.1.4 · 14e8a560 | 3.1.5 · mẫu 5 dòng | core/context315.py core/restore314.py core/cleaning302.py | Python | PARTIALLY_WORKING | HIGH | R02 |
| FEAT-034 | Liên kết web trực tiếp — Chưa có xác nhận cần tự lấy nội dung URL thay cho nhập tệp hoặc dán | REQ-034 | 3.1.4 · 14e8a560 | ? | app/import310.py | Mạng | NOT_IMPLEMENTED | MEDIUM | Chờ xác nhận |
| FEAT-035 | Tổng thời gian hàng đợi — Cộng thời gian chạy của các lượt, không tính lúc tạm dừng | REQ-035 | chưa phát hành | tests/test_queue_flow.py | core/queue30.py app/dashboard30.py | SQLite | ACTIVE | LOW | Bỏ thay đổi của đợt này |
| FEAT-036 | Ghép MP4 từ giọng đã xong — Mỗi lượt giọng đã xong thêm đúng một lượt MP4, không tạo lại giọng | REQ-036 | chưa phát hành | tests/test_queue_flow.py | core/queue30.py app/dashboard30.py | SQLite, FFmpeg | ACTIVE | LOW | Bỏ thay đổi của đợt này |
| FEAT-037 | Cảnh báo thiếu thành phần — Báo tên tệp FFmpeg hoặc model còn thiếu khi mở app | REQ-037 | chưa phát hành | tests/test_desktop.py | core/health.py app/dashboard30.py | Hệ tệp | ACTIVE | LOW | Bỏ thay đổi của đợt này |


FEAT-004 · 3.1.6 · core/subtitle_detector.py gọi bộ lọc trước verify và verify_english. Tiếng Anh giữ chế độ bảo thủ, loại URL riêng khi bật lọc ở chế độ cân bằng hoặc sâu.


3.1.7 · FEAT-004, FEAT-006, FEAT-007, FEAT-013, FEAT-023. Mã chính trong core/duplicates317.py, app/editor35.py, app/subtitle_editor_tab.py, app/review33.py, app/studio21.py và app/book_tab.py. Giữ cấu hình chuyên sâu, Thanh lọc, lọc chính xác/tích cực và đọc Anh cho sách. Người dùng yêu cầu bỏ các nút lọc link riêng, nhập không ID, MP4 nâng cao, dò model và Send to Editor ở tab OCR.

3.1.8 · FEAT-007/008 · Biên tập hỗ trợ SRT, TXT chia khối, VTT, YouTube, TXT theo mốc, theo dòng và VietCheck. Giữ xem trước, offset, lịch sử và hoàn tác.

## Phân loại Phase 5 (23/12/2026)

Cột "Trạng thái" trong bảng trên cho biết có đường xử lý trong mã. Mục này cho biết đã chứng minh được đến đâu, trên mã đang sửa (nền 3.1.8 · 536782d), Linux, không phải Windows.

- **WORKING**: hành vi chính có test tự động chạy đạt, trong phạm vi ghi ở ghi chú.
- **BROKEN**: đã xác nhận hỏng trên mã hiện tại.
- **PARTIALLY IMPLEMENTED**: có đường xử lý nhưng còn thiếu sót đã biết.
- **UNVERIFIED**: cần model thật, dịch vụ, Windows hoặc thao tác giao diện mà chưa làm được.
- **DEPRECATED**: đã gỡ theo quyết định, giữ dấu vết.

WORKING: 18 · BROKEN: 0 · PARTIALLY IMPLEMENTED: 2 · UNVERIFIED: 16 · DEPRECATED: 1

Kết quả test ghi theo cả tệp; một tệp có thể kiểm nhiều chức năng. Lần chạy dùng manifest và model giả. Xem PHASE5_BASELINE.md.

### FEAT-001 · Video và xem trước

- Phân loại: **UNVERIFIED**
- Hiện thực: `Player`/`Canvas` hiển thị và tua video; `Reader` đọc khung và gọi FFprobe.
- Tệp: app/import_video_tab.py core/video_reader.py
- Phụ thuộc: Qt, FFprobe
- Test: test_ui (2 lỗi), test_update (2 lỗi, 1 đạt)
- Ghi chú: Hai tệp test cần model OCR thật. Chưa thử tua và phát trên màn hình thật.

### FEAT-002 · OCR vùng chọn

- Phân loại: **UNVERIFIED**
- Hiện thực: Vùng chọn chuẩn hóa theo khung đã xoay (`watermark`), khoảng bỏ đầu/cuối (`reading_range`), tần suất trong tab Đọc chữ.
- Tệp: app/subtitle_ocr_tab.py core/reading_range.py core/watermark.py
- Phụ thuộc: OpenCV
- Test: test_noise (1 lỗi, 23 đạt), test_watermark (2 đạt, 1 lỗi), test_adaptive (3 lỗi, 1 đạt)
- Ghi chú: `test_noise::test_roi_guard` mong báo lỗi khi chưa khoanh, còn app tự chọn 25% đáy khung: test cũ.

### FEAT-003 · OCR nhiều dòng

- Phân loại: **UNVERIFIED**
- Hiện thực: `multiline34` ghép hai dòng tiếng Việt theo hình học; `foreign35` cho Anh, Trung, Nhật, Hàn.
- Tệp: core/multiline34.py core/foreign35.py
- Phụ thuộc: OCR, OpenCV
- Test: test_release34 (5 đạt, 5 lỗi), test_release35 (1 lỗi, 4 đạt)
- Ghi chú: Phần bỏ phiếu chạy đạt; phần đọc chữ cần model PP-OCRv5 thật.

### FEAT-004 · Thanh lọc cục bộ

- Phân loại: **PARTIALLY IMPLEMENTED**
- Hiện thực: Thanh lọc cục bộ: `finishing.filter_dialogue` gọi `smart_cleanup.prepare`; `restore314` cho lượt mới; `context315` chỉ đề xuất duyệt.
- Tệp: core/context315.py core/finishing.py core/smart_cleanup.py core/restore314.py
- Phụ thuộc: viet_rank, Python
- Test: test_restore314 (đạt), test_frames316 (đạt), test_similarity317 (đạt), test_cleanup201 (đạt), test_smart12 (2 lỗi, 5 đạt), test_finishing (1 lỗi, 3 đạt), test_review (3 lỗi, 3 đạt), test_context (2 lỗi, 3 đạt)
- Ghi chú: Giữ mức PARTIALLY_WORKING của đợt trước. Với tệp xếp hạng từ giả, hai câu chỉ khác tên (Hanae/Hange) bị gộp, giống trên `main`; chưa kiểm được với `viet_rank.json` thật.

### FEAT-005 · Từ điển học theo dự án

- Phân loại: **WORKING**
- Hiện thực: Gói quy tắc trong `cleaning302`, duyệt và sao lưu qua `cleaning302_ui`, nhập XLSX.
- Tệp: core/cleaning302.py app/cleaning302_ui.py
- Phụ thuộc: JSON, XLSX
- Test: test_cleaning302 (đạt)

### FEAT-006 · Biên tập hàng loạt

- Phân loại: **WORKING**
- Hiện thực: `editor35` (sắp xếp, tìm và thay), `review33` (bản nháp duyệt), `Editor` trong tab Biên tập.
- Tệp: app/editor35.py app/review33.py app/subtitle_editor_tab.py
- Phụ thuộc: Qt
- Test: test_editor317 (đạt), test_release35 (1 lỗi, 4 đạt)
- Ghi chú: `test_release35::test_foreign35` lỗi do thiếu model, không thuộc phần biên tập.

### FEAT-007 · TXT, SRT và VietCheck

- Phân loại: **WORKING**
- Hiện thực: `subtitle_manager` đọc/ghi SRT, TXT (ghi nguyên tử); `vietcheck` và `chat_txt` trao đổi tệp do người dùng thực hiện.
- Tệp: core/subtitle_manager.py core/vietcheck.py app/chat_txt.py
- Phụ thuộc: UTF-8
- Test: test_feature_contracts (đạt), test_import318 (đạt), test_release310 (đạt), test_gpt (đạt)

### FEAT-008 · Transcript ngoài

- Phân loại: **WORKING**
- Hiện thực: `transcript310` phân tích VTT, YouTube, TXT; `import310` xem trước, chọn khoảng và offset.
- Tệp: core/transcript310.py app/import310.py
- Phụ thuộc: UTF-8
- Test: test_release310 (đạt), test_release311 (đạt), test_import318 (đạt), test_import_ui318 (đạt)

### FEAT-009 · AI rà soát

- Phân loại: **UNVERIFIED**
- Hiện thực: Rà theo lô qua Ollama (`local_review`) hoặc Qwen đi kèm (`builtin_qwen`), giữ bản gốc khi đề xuất không an toàn.
- Tệp: core/local_review.py core/builtin_qwen.py core/cleaning302.py
- Phụ thuộc: Qwen, Ollama
- Test: test_local_review (đạt), test_builtin_qwen (2 lỗi, 1 đạt), test_review_speed (2 lỗi, 2 đạt)
- Ghi chú: Logic với bộ suy luận giả đạt; không có bộ chạy Qwen để thử thật.

### FEAT-010 · Dịch và Translation Lab

- Phân loại: **UNVERIFIED**
- Hiện thực: Hộp thoại dịch và AI Translation Lab; `translate` giữ nguyên cấu trúc dòng; `offline_nmt` dùng CTranslate2.
- Tệp: app/lab_tab.py app/translate_dialog.py core/translate.py core/offline_nmt.py
- Phụ thuộc: CTranslate2, dịch vụ tùy chọn
- Test: test_translate (1 lỗi, 8 đạt), test_google23 (đạt), test_nmt26 (2 lỗi, 2 đạt)
- Ghi chú: Phần giả lập đạt; không gọi dịch vụ thật, thiếu model NMT. `test_translate::test_ui` dùng hộp thoại giả không còn khớp mã hiện tại.

### FEAT-011 · Khóa dịch

- Phân loại: **UNVERIFIED**
- Hiện thực: `google_modes.translation_credential` lưu khóa vào Windows Credential Manager.
- Tệp: core/google_modes.py app/translate_dialog.py
- Phụ thuộc: Windows
- Test: test_release305 (đạt)
- Ghi chú: Đạt với kho khóa giả; cần thử trên Windows.

### FEAT-012 · Giọng và vai

- Phân loại: **UNVERIFIED**
- Hiện thực: Cấu hình vai A/B/C ở `voice_studio_tab`; `voice_manager` sinh giọng; `multi` gọi Nano, Edge và dịch vụ khác.
- Tệp: app/voice_studio_tab.py tts/voice_manager.py tts/multi.py
- Phụ thuộc: VieNeu, Piper, Edge, Azure, Google, Local API
- Test: test_voice27 (1 lỗi, 5 đạt), test_performance18 (2 lỗi, 4 đạt), test_desktop (đạt), test_tts (1 đạt, 1 lỗi)
- Ghi chú: Không có model VieNeu/Piper thật và không gọi dịch vụ trả phí.

### FEAT-013 · Tiếng Anh

- Phân loại: **UNVERIFIED**
- Hiện thực: `core/english312.install` tải Piper Lessac, kiểm SHA và thử âm thanh.
- Tệp: app/english312.py core/english312.py app/options22.py
- Phụ thuộc: Piper, HTTPS
- Test: test_release312 (đạt), test_release313 (đạt)
- Ghi chú: Đạt với tải giả; chưa tải và nghe thật.

### FEAT-014 · Đồng bộ thoại

- Phân loại: **WORKING**
- Hiện thực: `audio_sync.prepare/fit` đổi tốc độ bằng FFmpeg đến mức tối đa đã chọn; `auto_timing` xếp đoạn không cắt mẫu.
- Tệp: core/audio_sync.py core/auto_timing.py
- Phụ thuộc: NumPy, FFmpeg
- Test: test_pipeline (đạt), test_fit_cache (đạt), test_auto_timing (7 đạt, 1 lỗi)
- Ghi chú: Chạy FFmpeg thật với giọng tổng hợp giả.

### FEAT-015 · Trộn âm

- Phân loại: **WORKING**
- Hiện thực: `audio_mixer.mix` trộn gốc, thoại, hiệu ứng; `separate.isolate` tách nền bằng Inst HQ 3.
- Tệp: core/audio_mixer.py app/audio_mixer_tab.py core/separate.py
- Phụ thuộc: FFmpeg, ONNX
- Test: test_studio21 (đạt), test_queue304 (đạt), test_video_export (4 lỗi)
- Ghi chú: WORKING áp dụng cho trộn cơ bản. Tách nền bằng model: UNVERIFIED.

### FEAT-016 · MP4 nhanh và thường

- Phân loại: **WORKING**
- Hiện thực: Nhanh: `quick24` mã hóa AAC theo khối và lưu checkpoint. Thường: `audio_mixer` rồi `video_exporter`.
- Tệp: core/quick24.py core/video_exporter.py app/export_tab.py
- Phụ thuộc: FFmpeg
- Test: test_quick24 (đạt), test_quick26 (đạt), test_queue304 (đạt), test_release32 (đạt)
- Ghi chú: Đã chạy thử trên video thật bằng giọng tổng hợp giả. `test_video_export` cần model.

### FEAT-017 · Kiểm tra MP3 ngoài

- Phân loại: **WORKING**
- Hiện thực: `narration.verify` so số đoạn, lời, vai, mốc với `.timing.json`; tab Xuất hỏi trước khi ghép trực tiếp.
- Tệp: app/export_tab.py core/quick24.py
- Phụ thuộc: FFprobe, timing JSON
- Test: test_narration_guard (đạt), test_release32 (đạt)
- Ghi chú: Phần phát hiện đã có test mới; hộp hỏi Có/Không chưa được bấm thử.

### FEAT-018 · Dự án di động

- Phân loại: **WORKING**
- Hiện thực: `portable16` tham chiếu tương đối và chuyển thư mục; `projects25` đặt thư mục theo tên; `workspace` lưu nháp.
- Tệp: core/portable16.py core/projects25.py app/workspace.py
- Phụ thuộc: Hệ tệp
- Test: test_portable16 (đạt), test_projects25 (đạt), test_book27 (đạt)
- Ghi chú: Chưa thử chuyển giữa hai máy Windows.

### FEAT-019 · Tạm dừng và phục hồi

- Phân loại: **WORKING**
- Hiện thực: Nhật ký theo phim (`process15`), lượt dở (`resume13`), đệm giọng theo cấu hình (`tts_cache`).
- Tệp: app/resume13.py tts/tts_cache.py app/process15.py
- Phụ thuộc: Hệ tệp
- Test: test_process15 (đạt), test_resume13 (đạt), test_portable16 (đạt), test_pipeline (đạt)
- Ghi chú: Giọng trong test là giả.

### FEAT-020 · FIFO và nhiều dự án

- Phân loại: **WORKING**
- Hiện thực: `queue30.Store` (SQLite WAL), `dashboard30` điều phối, mỗi lượt một tiến trình `runner30`.
- Tệp: core/queue30.py app/dashboard30.py app/runner30.py
- Phụ thuộc: SQLite WAL, QProcess
- Test: test_queue303_store (đạt), test_queue304 (đạt), test_queue_flow (đạt), test_queue30 (2 lỗi, 4 đạt)
- Ghi chú: Hai lỗi của `test_queue30` do thiếu model VieNeu và giọng giả chạy quá nhanh.

### FEAT-021 · Tuyến transcript có sẵn

- Phân loại: **WORKING**
- Hiện thực: Các chế độ `mp4`, `translate310`, `dub310` trong `runner30`, không chạy lại OCR.
- Tệp: app/runner30.py core/queue30.py
- Phụ thuộc: SQLite, TTS
- Test: test_modes301 (2 lỗi, 7 đạt), test_release310 (đạt), test_queue303_store (đạt)
- Ghi chú: Đạt với model và Piper giả. Hai lỗi `test_mux` do danh sách chế độ mong đợi trong test đã cũ.

### FEAT-022 · Auto Process

- Phân loại: **UNVERIFIED**
- Hiện thực: `auto27` mô tả và kiểm cấu hình; `main_window` chạy OCR, duyệt, giọng, xuất.
- Tệp: app/main_window.py app/auto27.py app/options22.py
- Phụ thuộc: Qt, OCR
- Test: test_modes301 (2 lỗi, 7 đạt), test_workspace21 (đạt), test_auto198 (đạt)
- Ghi chú: Luồng đạt với model giả; chưa chạy trọn với OCR và giọng thật.

### FEAT-023 · Sách nói

- Phân loại: **WORKING**
- Hiện thực: `book27` dự án và đệm đoạn; `reader28` tách câu; `book_tab` giao diện.
- Tệp: app/book_tab.py core/book27.py core/reader28.py
- Phụ thuộc: Piper, FFmpeg
- Test: test_book27 (đạt), test_release30 (8 đạt, 1 bỏ qua, 1 treo ở hộp thoại), test_release31 (đạt), test_release28 (2 lỗi, 6 đạt, 1 bỏ qua)
- Ghi chú: WORKING cho chia đoạn, lưu và tiếp tục; giọng là giả.

### FEAT-024 · Phát âm

- Phân loại: **UNVERIFIED**
- Hiện thực: Một từ điển dùng chung trong `tts/pronunciation`, giao diện `dictionary30`.
- Tệp: tts/pronunciation.py app/dictionary30.py
- Phụ thuộc: UTF-8
- Test: test_release30 (8 đạt, 1 bỏ qua, 1 treo ở hộp thoại), test_release28 (2 lỗi, 6 đạt, 1 bỏ qua)
- Ghi chú: `test_release28::test_text` và `test_mixed` lỗi trên cả `main`; chưa phân định.

### FEAT-025 · Cắt và nối

- Phân loại: **UNVERIFIED**
- Hiện thực: `trim229` cắt; `merger` + `media21` sắp và ghép.
- Tệp: app/merger.py core/media21.py core/trim229.py
- Phụ thuộc: FFmpeg
- Test: test_delivery229 (đạt)
- Ghi chú: Phần cắt có test đạt; phần ghép không có test.

### FEAT-026 · Property và tối ưu

- Phân loại: **WORKING**
- Hiện thực: `properties17` đọc CPU/RAM; `performance18` chọn số worker; tab Property.
- Tệp: core/properties17.py core/performance18.py app/property_tab.py
- Phụ thuộc: Windows, ONNX
- Test: test_memory21 (đạt), test_property17 (đạt), test_workers28 (đạt), test_comparison19 (đạt)
- Ghi chú: API bộ nhớ của Windows chưa chạy thật.

### FEAT-027 · Vệ sinh bộ nhớ

- Phân loại: **WORKING**
- Hiện thực: `local229.inventory/remove` chỉ xóa tệp đã ghi nhận trong thư mục dữ liệu; bỏ qua dự án.
- Tệp: app/tools229.py core/local229.py
- Phụ thuộc: Hệ tệp
- Test: test_delivery229 (đạt), test_v200 (1 lỗi, 3 đạt)
- Ghi chú: `test_v200::test_controls` đặt tệp ngoài thư mục dữ liệu rồi mong bị xóa: test cũ, chốt an toàn hiện tại đúng.

### FEAT-028 · Giao diện

- Phân loại: **UNVERIFIED**
- Hiện thực: `appearance28` chỉ dịch phần hiển thị; `widgets` chặn lăn chuột đổi giá trị.
- Tệp: app/appearance28.py app/widgets.py
- Phụ thuộc: Qt
- Test: test_release305 (đạt), test_release30 (8 đạt, 1 bỏ qua, 1 treo ở hộp thoại), test_baseline_ui (đạt)
- Ghi chú: Đổi nhãn và chặn cuộn có test đạt; giao diện sáng/tối và tiếng Anh chưa xem thật.

### FEAT-029 · Cài AI

- Phân loại: **UNVERIFIED**
- Hiện thực: `ai_inventory` kiểm tệp sẵn có, `ai_manager`/`ai_setup` cài và chọn model.
- Tệp: app/ai_manager.py app/ai_setup.py core/ai_inventory.py
- Phụ thuộc: Hệ tệp, mạng tùy chọn
- Test: test_ai_inventory (1 lỗi, 6 đạt), test_ai_storage (đạt), test_v200 (1 lỗi, 3 đạt)
- Ghi chú: Không tải model thật.

### FEAT-030 · Windows setup

- Phân loại: **UNVERIFIED**
- Hiện thực: `assemble_from_full.py` dựng Full từ bản nền; `packaging/delta314` dựng updater; cài bằng NSIS.
- Tệp: packaging/assemble_from_full.py packaging/delta314/build.py
- Phụ thuộc: NSIS, 7-Zip, GCC
- Test: không có test tự động chạy được ở đây
- Ghi chú: Cần ZIP nền và Windows. `packaging/build_windows.bat` còn dựng bản Inno ghi 2.2.0.

### FEAT-031 · Drive Connection

- Phân loại: **DEPRECATED**
- Hiện thực: `drive229`, `link28` còn trong mã; tab Drive đã gỡ từ 2.2.32 theo yêu cầu chủ dự án.
- Tệp: app/tools229.py core/drive229.py core/link28.py
- Phụ thuộc: Mã cũ không kích hoạt
- Test: test_drive29 (đạt), test_delivery229 (đạt)
- Ghi chú: Giữ nguyên mã, không bật lại, không xóa khi chưa được duyệt.

### FEAT-032 · Lịch sử hàng đợi

- Phân loại: **UNVERIFIED**
- Hiện thực: `queue30.MODES` giữ tên chế độ cũ (`auto`, `review301`, ...).
- Tệp: core/queue30.py app/runner30.py
- Phụ thuộc: SQLite
- Test: test_queue303_store (đạt), test_feature_contracts (đạt), test_baseline_ui (đạt)
- Ghi chú: Chưa mở cơ sở dữ liệu thật của phiên bản cũ.

### FEAT-033 · Phát hiện OCR nhiễu dày

- Phân loại: **PARTIALLY IMPLEMENTED**
- Hiện thực: `context315.dense` đánh dấu dòng nhiễu dày để duyệt.
- Tệp: core/context315.py core/restore314.py core/cleaning302.py
- Phụ thuộc: Python
- Test: test_feature_contracts (đạt)
- Ghi chú: Giữ mức PARTIALLY_WORKING: mới đối chứng bằng mẫu nhỏ.

### FEAT-034 · Liên kết web trực tiếp

- Phân loại: **UNVERIFIED**
- Hiện thực: Chưa triển khai: app không tự tải nội dung URL.
- Tệp: app/import310.py
- Phụ thuộc: Mạng
- Test: không có test tự động chạy được ở đây
- Ghi chú: Yêu cầu chưa được xác nhận; không thêm.

### FEAT-035 · Tổng thời gian hàng đợi

- Phân loại: **WORKING**
- Hiện thực: `queue30.Store.run_seconds` cộng thời gian chạy từ nhật ký, hiện trong tổng kết hàng đợi.
- Tệp: core/queue30.py app/dashboard30.py
- Phụ thuộc: SQLite
- Test: test_queue_flow (đạt)
- Ghi chú: Mới trong đợt này, chưa phát hành.

### FEAT-036 · Ghép MP4 từ giọng đã xong

- Phân loại: **WORKING**
- Hiện thực: Nút "Giọng đã xong → thêm lượt MP4" gọi `Store.add_voice_exports`, dùng lại MP3 và `.timing.json`.
- Tệp: core/queue30.py app/dashboard30.py
- Phụ thuộc: SQLite, FFmpeg
- Test: test_queue_flow (đạt)
- Ghi chú: Mới trong đợt này. Đã chạy trọn với giọng giả.

### FEAT-037 · Cảnh báo thiếu thành phần

- Phân loại: **WORKING**
- Hiện thực: `core/health` kiểm FFmpeg, FFprobe, model trong manifest; hiện ở Dashboard và trình biên tập.
- Tệp: core/health.py app/dashboard30.py
- Phụ thuộc: Hệ tệp
- Test: test_desktop (đạt)
- Ghi chú: Mới trong đợt này. Không kiểm SHA khi khởi động.

3.1.10 · FEAT-004, FEAT-006, FEAT-033. Mã chính trong core/duplicates3110.py, app/editor35.py, app/review33.py, app/subtitle_editor_tab.py. Người dùng yêu cầu bỏ nút Khôi phục Timeline và hộp lọc OCR khỏi hàng công cụ ngày 23/12/2026; thay bằng tiêu đề STT / Bắt đầu và menu tiêu đề OCR. Test: test_cleaning3110, test_replace3110 (đạt trên Linux).

3.1.11 · FEAT-006, FEAT-033. Replace.rewritten trong app/editor35.py; Details.sort, rank trong app/review33.py. Test: test_replace3110 (đạt trên Linux).

3.1.12 · FEAT-006. without, Replace.remaining, agreed, commit trong app/editor35.py. Test: test_replace3110 (đạt trên Linux).
