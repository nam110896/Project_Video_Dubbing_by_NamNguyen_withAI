# Kiểm thử tự động (Phase 6)

## Cách chạy

```
pip install -r requirements.txt -r requirements-dev.txt
python scripts/check_features.py     # cổng bắt buộc, gồm bộ QA
ruff check .
mypy
pip-audit -r requirements.txt
```

Bộ QA riêng: `python -m pytest --noconftest tests/test_qa_*.py`. Cần FFmpeg và FFprobe; không cần model, khóa API hay mạng (kết nối mạng bị chặn trong lúc test). Video và giọng mẫu được FFmpeg/NumPy tự sinh, không lưu tệp nhị phân trong Git.

## Phạm vi

| # | Yêu cầu | Tệp | Cách kiểm |
|---|---|---|---|
| 1 | Đọc phụ đề | test_qa_subtitles | SRT, VTT, YouTube, CRLF, BOM, khối hỏng |
| 2 | Giữ mốc thời gian | test_qa_subtitles | Vòng ghi-đọc đến mili giây, ID, vai, vượt video |
| 3 | Thứ tự dịch | test_qa_subtitles | 200 dòng nhiều lô, dịch vụ giả, thiếu/thừa dòng, chạy tiếp |
| 4 | Đoạn rỗng | test_qa_subtitles | Dòng trắng, tệp rỗng, mốc không có lời |
| 5 | Unicode, tiếng Việt | test_qa_subtitles | NFD→NFC, tên tệp có dấu, tệp sai mã hóa |
| 6 | Lỗi TTS | test_qa_tts | Piper, Google, Azure giả: im lặng, WAV cụt, sập, vượt số ký tự, hủy |
| 7 | Đồng bộ âm | test_qa_media | Vị trí mẫu, giới hạn 1,35×, chồng tiếng, vượt cuối video |
| 8 | Lỗi FFmpeg | test_qa_media | Đầu vào hỏng, thiếu FFmpeg, ghi dở |
| 9 | Gián đoạn | test_qa_recovery | App tắt giữa lượt, hai cửa sổ, ghi dở dự án |
| 10 | Hủy | test_qa_media, test_qa_tts | Dừng FFmpeg, hủy xuất ở ba thời điểm |
| 11 | Dọn tệp tạm | test_qa_media | Không còn .dub-, .tmp sau khi xong, lỗi hoặc hủy |
| 12 | Kiểm đầu ra | test_qa_media | Codec, thời lượng, giải mã hết tệp, không ghi đè |

Edge TTS và Local API chưa có test lỗi trong bộ này.

## Thử khả năng bắt lỗi

Cài cố ý 6 lỗi vào bản sao: đảo thứ tự dịch, nhận giọng im lặng, trộn sai vị trí, không dọn tệp tạm, không kill FFmpeg, không tạm dừng lượt dở. Lần đầu bắt được 4. Đã thêm test chồng tiếng cho lỗi trộn. Lỗi "không kill FFmpeg" không bị bắt vì vòng đọc tiến độ cũng tự dừng khi hủy; trường hợp FFmpeg không in tiến độ chưa có test.

## Lỗi tìm được và nguyên nhân gốc

| Phát hiện | Nguyên nhân | Xử lý |
|---|---|---|
| CI sẽ hỏng với `No module named 'PySide6'` | test_desktop, test_baseline_ui (Phase 4–5) được thêm vào check_features nhưng workflow không cài PySide6 | Đã thêm PySide6 và thư viện hệ thống vào workflow |
| Test QA xuất MP3 đòi cả WAV | Test viết sai: WAV trung gian cố ý nằm ở thư mục tạm | Sửa test |
| Test thiếu FFmpeg sẽ hỏng trên Windows | App tìm FFmpeg ở `bin\`, không qua PATH | Sửa test (chưa chạy trên Windows) |
| Ruff F821 ở reader28, local18 | Báo nhầm: biến được gán trước khi dùng lúc chạy | Bỏ qua theo tệp; đường local18 có test chạy qua |
| pip-audit: sentencepiece 0.2.0 (PYSEC-2026-1909) | Phiên bản ghim | Đề xuất 0.2.1, cần thử NMT trước; chưa đổi |
| pip-audit: pillow 13.0.0 (CVE-2026-137940) | `Pillow>=11` lấy bản mới nhất; chưa thấy bản sửa | Theo dõi; chưa đổi |

## Test cũ còn lỗi (có sẵn trên 3.1.8)

| Nhóm | Tệp | Nguyên nhân |
|---|---|---|
| Thiếu model hoặc bộ chạy | adaptive, ai_inventory, audio_sync, auto_timing, builtin_qwen, fast199, nmt26, ocr, performance18, release33, release34, release35, timing, tts, ui, video_export, voice27, watermark và phần lớn ui25, tracks30, queue30 | Repo không chứa model; môi trường này không tải được |
| Test cũ so với mã | ui25::test_clean_ui | Còn đòi tab Drive đã gỡ |
| | noise::test_roi_guard | App nay tự chọn 25% đáy khung |
| | v200::test_controls | Đặt tệp ngoài thư mục dữ liệu rồi mong bị xóa |
| | modes301::test_mux | Danh sách chế độ mong đợi thiếu chế độ mới |
| | translate::test_ui | Hộp thoại giả không bấm nút xác nhận |
| Treo | steps22, earliest, release30 (mỗi tệp một test) | Hộp thoại chờ người bấm khi chạy không màn hình |
| Chưa xác định | smart12, review, finishing, context, release28, 22::test_settings, review_speed::test_quick, update::test_preview | Có thể do `viet_rank.json` ở đây là tệp giả; chưa chứng minh |

## Chưa làm

- Chưa chạy GitHub Actions (chưa đẩy nhánh). Đã mô phỏng job Linux bằng Python 3.12; job Windows chưa chạy lần nào.
- mypy chỉ kiểm `config`, `core`, `tts` ở mức mặc định; `app/` chưa kiểm. Hai module được tắt một mã lỗi.
- Ruff chỉ kiểm lỗi (E9, F), không kiểm văn phong.
- pip-audit trong CI chỉ báo, không chặn.
