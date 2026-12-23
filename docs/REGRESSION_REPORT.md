# Báo cáo hồi quy

So sánh trước thay đổi tại 14e8a560. Các đầu vào thật ở máy kiểm thử riêng. Không đưa phim, phụ đề khách hàng hoặc dữ liệu cá nhân lên Git.

## R01 · FEAT-004 · HIGH · CONFIRMED

Thay sai cụm đa nghĩa. Chạy cùng đầu vào tổng hợp trên đường xử lý cũ và mới. Bản 3.0.2 chỉ chuẩn hóa hoặc gợi ý với hai câu đối chứng. Bản 3.1.4 ở Cân bằng cho “Con gái quà tặng mẹ.” thay vì “Con gói quà tặng mẹ.” và “Ban nãy giờ đi đâu vậy?” thay vì “Bà nãy giờ đi đâu vậy?”. Điểm nghi ngờ 14e8a560. Bản tham chiếu 852f0bf3 cho hành vi bộ lọc cũ, chưa xác nhận toàn bộ GUI. core/restore314.py dùng PAT và fix theo cụm, sau đó kiểm tra c.risk chủ yếu cho số và phủ định. Rủi ro là đọc sai khi Auto Process. Cần kiểm tra cả câu đúng đã có và bản OCR tương tự, bảo vệ tên, kiểm tra gộp và hoàn tác. Không mở rộng thay thế toàn cục.

## R02 · FEAT-033, FEAT-004 · HIGH · CONFIRMED defect, UNKNOWN regression

Tập 13 có 665 dòng. Năm dòng đầu từ 00:01:31,100 đến 00:01:33,600 chứa chuỗi số, chữ lẫn ký hiệu. Cả năm còn trong đầu ra Cân bằng 14e8a560. Những cờ duyệt thông thường không mặc nhiên ngăn TTS. core/transcript_cleanup.py symbol_noise đếm ký hiệu nhưng chuỗi trộn nhiều số và chữ có thể không chạm ngưỡng. core/restore314.py noise_reason kiểm tra một số dạng hẹp. Không có bằng chứng một phiên bản cũ lọc đúng cả năm. Không xác định commit bắt đầu. Đề xuất nhận diện riêng có đối chứng, duyệt trên khung gốc. Kiểm tra với REQ-033.

## R03 · FEAT-004 · MEDIUM · CONFIRMED variation

Cùng mã 14e8a560, cùng SRT tập 13, Cân bằng cho 519 hàng khi thiếu model xếp hạng và 466 khi có model thử từ gói cũ. Trường hợp có model loại 28 dòng, gộp bớt 171. Tập 12 với model giữ 327/548. Chế độ An toàn giữ 665 và 548 dòng tương ứng. Không có đáp án chuẩn từ âm thanh. Không biết commit cuối có kết quả giống nhau. core/restore314.py restore kiểm tra MODELS/viet_rank.json trước prepare, similar và clarity. Hành vi dự phòng này có từ 14e8a560. Kiểm tra tài nguyên khi so sánh máy. Không buộc tải model trong CI.

## R04 · FEAT-004, FEAT-005 · HIGH · CONFIRMED historical, partly recovered

dd4b17fe còn gọi core.finishing.filter_dialogue từ app/subtitle_editor_tab.py. 852f0bf3 chuyển sang app/cleaning302_ui.py và core/cleaning302.py. Trong đường thủ công cũ continuous_ocr mặc định False, cặp trùng chỉ được gắn cờ. 14e8a560 nối thêm snapshot314 và restore314, giữ nhánh snapshot cũ cho lượt đang dở. Xác nhận bằng mã Git và thử đối chứng thuật toán. Chưa xác minh giao diện cũ trong Windows. Kiểm tra cặp trùng cùng vai ở mốc sớm nhất, khác vai, số lượng, phủ định và không tự đổi snapshot. Không khôi phục toàn bộ code cũ.

## R05 · FEAT-005 · LOW · CONFIRMED documentation

README phần Thanh lọc giữ mô tả 860 quy tắc của 852f0bf3 sau khi 14e8a560 thêm core/rules314.py. Kho cơ sở có 860, bổ sung 355 ID để đạt 1.215 trong gói mặc định. Quy tắc phát hiện, đề xuất và tự sửa khác nhau. Đối chiếu snapshot314 và chỉnh README, kiểm thử bằng test_restore314.

## Ngoại lệ và phần chưa xác minh

- FEAT-031 được chủ dự án yêu cầu gỡ. app/tools229.py tại 5d7fff87 còn Drive Connection, dd4b17fe bỏ khỏi dãy tab. core/drive229.py và core/link28.py còn trên đĩa không chứng minh UI còn hoạt động. Không xóa hay tái kích hoạt. Nhập VTT vẫn độc lập.
- FEAT-028 · LOW · SUSPECTED. Còn chuỗi tiếng Việt trong cờ core/restore314.py. Chưa biết lớp dịch lúc chạy bao phủ hết không. Chưa có commit xác nhận hoàn chỉnh, cần mở bảng xem trước ở cả hai ngôn ngữ để kiểm tra.
- Các rủi ro ngoài phạm vi đã thử vẫn cần ma trận thủ công, đặc biệt Windows, model thật, provider trả phí, phát âm và media dài.

## Kiểm chứng sau phê duyệt · 3.1.5

Người dùng chọn sửa theo ngữ cảnh, đánh dấu nhiễu để duyệt và giữ hoàn tác. Trên 3.1.4 có ba kiểm thử tái hiện lỗi. Trên nhánh thử cả ba đạt. R01 giữ động từ trong “Con gói quà tặng mẹ.” và chủ ngữ trong “Bà nãy giờ đi đâu vậy?”. Vẫn sửa “Có một người con gói rất đẹp.”. R02 phát hiện cả năm dòng đầu tập 13, không tự xóa. Tắt lọc nhiễu sẽ tắt cờ OCR-DENSE. Chỉ lượt dùng cấu hình mới mới bật review315.

| Dữ liệu | Đầu vào | An toàn | Cân bằng thiếu model | Cân bằng có model thử | ID cần duyệt mới |
|---|---:|---:|---:|---:|---|
| Tập 12 | 548 | 548 | 362 | 327 | Không |
| Tập 13 | 665 | 665 | 519 | 466 | 1–5 |

Đã kiểm tra hai chế độ với và không có viet_rank.json từ gói 2.2.2. Cả tám lần đều khớp đầu ra của cấu hình tắt review315 trên cùng mẫu, giữ thứ tự nguồn khi mở lại nhóm và qua validate. Cờ duyệt nằm trong quyết định lọc. Không lưu mẫu riêng hoặc model trong Git. Chưa đo độ chính xác với âm thanh chuẩn. Quy tắc dựa vào từ lân cận trong câu, có thể bỏ sót hoặc chặn chỉnh sửa khác trong cùng dòng. Auto Process có thể đọc cả dòng nhiễu nếu chưa duyệt.

BLOCKED · Chưa xác minh toàn bộ tag, release, quy tắc bảo vệ nhánh và lịch sử ngoài các commit truy cập được.
REASON · Phiên kết nối chỉ cung cấp một phần thông tin kho.
REQUIRED ACCESS OR INPUT · Danh sách refs, release và cài đặt bảo vệ từ chủ kho.
NEXT ACTION · Đối chiếu SHA mới với HISTORY.md trước khi mở rộng phạm vi kết luận.


3.1.6 · Đã thử khôi phục từ checkpoint thô khi ngắt bước đối chiếu. Không sửa transcript cũ. Có thể quay lại bằng bản sao 3.1.5 và dữ liệu trước khi thử.


3.1.7 · Mã nguồn từng dùng chung cột STT và ID, gộp thủ công đánh lại cả bảng. Thuật toán cũ còn bỏ sót nhóm OCR xen kẽ các biến thể. Dùng tests/test_similarity317.py và tests/test_editor317.py. Không coi mức 70% là bằng chứng đủ để xóa. Giữ dự án và bản cài 3.1.6 trước khi nâng cấp để quay lui.

3.1.8 · Nền 3.1.7 (3c411fcc). Mẫu 305 câu từng chứa [Vai A] trong toàn bộ lời thoại. Đã đối chiếu nhập, lưu và xuất qua Qt offscreen, giữ đủ 305 câu và mốc. Đạt 55 unittest, 58 pytest và 6 Qt riêng. Chưa chạy Windows thật. Sao lưu dự án trước khi cập nhật. Đóng app và phục hồi bản sao 3.1.7 nếu cần quay lui.

Chưa phát hành · FEAT-014: tái hiện được lỗi dùng lại .fit.wav cũ sau khi tạo lại giọng, đã sửa trong core/audio_sync.py, kiểm thử tests/test_fit_cache.py. Tệp .fit.wav tạo trước bản sửa không được dùng lại, app căn lại một lần. Chưa kiểm thử trên Windows.

## Chưa phát hành — tối ưu pipeline (Phase 2)

- Giọng đọc im lặng hoàn toàn cho câu có chữ/số nay bị coi là lỗi, không được lưu cache.
- Sau khi ghép, báo số câu đọc lấn sang câu kế (không đổi mốc thời gian hay âm thanh).
- Ước tính dung lượng trống tính theo đúng các tệp trung gian được tạo.
- Ghi tệp lỗi không để lại tệp tạm; cài model tách nhạc lỗi giữ nguyên model cũ.

Kiểm tra trên Linux: tests/test_pipeline.py, check_features, check_preservation và xuất thật mono/stereo/5.1/WEBM/không audio đạt.
Toàn bộ test so với main: không có lỗi mới; các lỗi sẵn có giữ nguyên (nhiều lỗi do thiếu model).
Chưa kiểm tra trên Windows và với model thật.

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

## Phase 5 (23/12/2026)

So với 536782d: xem PHASE5_BASELINE.md. Không có lỗi test mới do nhánh. Chưa thử Windows và model thật.

## 3.1.10 (23/12/2026) · nền d9d97ca, gồm các commit 3.1.9

| Lỗi tái hiện trên nền | Nguyên nhân | Test ngăn tái diễn |
|---|---|---|
| Câu trùng lọt khi có nhiễu xen giữa; nhóm năm bản đọc bị tách đôi | restore314 chỉ so với dòng liền trước, kể cả dòng đã bỏ; consolidate dừng ở dòng rỗng. ID khuyết không phải nguyên nhân | test_cleaning3110: test_b_five_readings, test_noise_between_and_clipped_readings |
| Dòng vừa thay biến mất khỏi bảng | Ô lọc nhanh ẩn dòng, dữ liệu vẫn còn | test_replace3110: test_hidden_edit_is_announced |
| Thay bằng ô trống xóa chữ trong câu | Chỉ kiểm tra khi cả câu trống | test_blank_replacement_never_deletes |
| Lưu lỗi làm mất lịch sử hoàn tác | fill() xóa lịch sử trước khi lưu | test_failed_save_restores_everything |

Không tái hiện được việc mất dòng khi lưu hoặc mở lại (test_only_the_match_changes_and_survives_reopen, test_305_lines_with_roles).

So sánh trên mẫu tổng hợp có đáp án (python scripts/compare_cleaning.py), không có viet_rank.json:

| Chỉ số | Trước | Sau |
|---|---|---|
| Số dòng đầu vào | 740 | 740 |
| Số dòng nhiễu bỏ | 92 | 92 |
| Nhóm trùng | 37 | 149 |
| Dòng được gộp vào dòng khác | 49 | 235 |
| Dòng cần duyệt | 336 | 13 |
| Số câu còn lại (đúng phải có 413) | 599 | 413 |
| Câu đúng cả lời lẫn mốc | 281 | 413 |
| Gộp nhầm hai câu khác nhau | 0 | 0 |
| Thời gian chạy (giây) | 0,49 | 0,41 |

Mẫu này do kiểm thử tự sinh, lỗi OCR đơn giản hơn phim thật, nên không suy ra tỷ lệ trên phim thật. Model viet_rank.json không có trong Git; nhánh có model được thử bằng bản thay thế nhỏ.
sentencepiece 0.2.0 và 0.2.1 cho kết quả tách và ghép chữ giống nhau trên một model tự huấn luyện; chưa thử với model NMT thật.
Toàn bộ tệp test so với nền: không có lỗi mới. Chưa chạy trên Windows.
Quay lui: chép app, core, tts trong backup_before_3.1.10 đè lên _internal, hoặc revert PR.

## 3.1.11 (23/12/2026) · nền e87051e

Thay đổi theo yêu cầu, không phải sửa lỗi: test_blank_replacement_never_deletes đổi kỳ vọng từ "không thay gì" sang "không xóa khi chưa xác nhận và không làm trống câu". Test mới: test_space_and_empty_replacements, test_one_blank_replacement_keeps_a_line_that_would_be_empty, test_cleaning_preview_sorts_by_what_needs_review.
Quay lui: chép app, core, tts trong backup_before_3.1.11 đè lên _internal, hoặc revert PR.

## 3.1.12 (23/12/2026) · nền 28e6e47

| Hiện tượng | Nguyên nhân | Test |
|---|---|---|
| Bỏ cụm từ đầu câu còn lại dấu chấm thừa ". ngoài…" | without chỉ dọn dấu cách, không dọn dấu câu | test_space_and_empty_replacements |
| Câu hết chữ không thể bỏ bằng Thay thế | 3.1.11 luôn giữ nguyên câu đó | test_blank_replacement_never_deletes, test_one_blank_replacement_keeps_a_line_that_would_be_empty |

Hai test sau đổi kỳ vọng theo yêu cầu mới. test_delete_phrase_is_separate_and_confirmed chuyển sang danh sách TXT vì nút này chỉ còn dùng ở đó.
Quay lui: chép app, core, tts trong backup_before_3.1.12 đè lên _internal, hoặc revert PR.
