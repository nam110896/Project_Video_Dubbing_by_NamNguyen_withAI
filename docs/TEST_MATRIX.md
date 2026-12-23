# Ma trận xác minh

| Chức năng | Yêu cầu | Phép thử hoặc thao tác thủ công | Bằng chứng trong đợt audit |
|---|---|---|---|
| FEAT-001 | REQ-001 | Mở MP4 rồi tua đến 90 s và so hình với thời gian | TEST NOT RUN · thủ công |
| FEAT-002 | REQ-002 | Lưu vùng, mở lại rồi kiểm tra không có chữ ngoài vùng | TEST NOT RUN · thủ công |
| FEAT-003 | REQ-003 | Thử hai dòng Việt và Anh rồi kiểm tra khi dòng trên đổi riêng | TEST NOT RUN · thủ công |
| FEAT-004 | REQ-004 | tests/test_restore314.py và đối chiếu tập 12, 13 | Bộ lọc và mốc · test_cleaning3110 đạt trên Linux · phim thật chưa chạy |
| FEAT-005 | REQ-005 | tests/test_cleaning302.py với hai nguồn, khôi phục và thử quy tắc xung đột | Luật, backup |
| FEAT-006 | REQ-006 | Sắp theo OCR, sửa hai hàng rồi bỏ chọn một hàng, lưu và mở lại | test_replace3110, test_editor317 đạt trên Linux · Windows chưa chạy |
| FEAT-007 | REQ-007 | Nhập và xuất lại SRT, so mốc, ID và mã BO | SRT |
| FEAT-008 | REQ-008 | tests/test_release310.py và test_release311.py, hủy khi chọn sai tập | Parser, offset |
| FEAT-009 | REQ-009 | Ngắt giữa lô và tiếp tục, so ID, kiểm tra guard_ai | TEST NOT RUN · thủ công |
| FEAT-010 | REQ-010 | Dịch offline 3 dòng, so hai model, phục hồi bản gốc | Tuyến dịch giả lập |
| FEAT-011 | REQ-011 | tests/test_release305.py, kiểm tra lại sau mở app bằng khóa giả | Mock |
| FEAT-012 | REQ-012 | Đổi giọng A sang B rồi trở lại A, xác minh cache và xác nhận chi phí | TEST NOT RUN · thủ công |
| FEAT-013 | REQ-013 | tests/test_release312.py và test_release313.py rồi thử nghe offline | Mock |
| FEAT-014 | REQ-014 | Đặt 1.35× với câu dài, kiểm tra không mất cuối câu | TEST NOT RUN · thủ công |
| FEAT-015 | REQ-015 | Thử có và không có Inst HQ 3, kiểm tra thông báo và âm lượng | TEST NOT RUN · thủ công |
| FEAT-016 | REQ-016 | Thử 0, 30, 100%, so thời lượng và stream video rồi đổi chế độ | TEST NOT RUN · thủ công |
| FEAT-017 | REQ-017 | Thử MP3 khác số hàng và từ chối, xác nhận không ghi đè | TEST NOT RUN · thủ công |
| FEAT-018 | REQ-018 | Di chuyển thư mục khi dừng ở 40%, kiểm tra mốc đã lưu | TEST NOT RUN · thủ công |
| FEAT-019 | REQ-019 | Dừng, đóng app, đổi giọng, chọn lại và tiếp tục | TEST NOT RUN · thủ công |
| FEAT-020 | REQ-020 | tests/test_queue303_store.py và test_queue304.py, thử hai cửa sổ | SQLite |
| FEAT-021 | REQ-021 | Kiểm tra mode mp4, translate310, dub310 với và không có TXT | Tuyến xử lý |
| FEAT-022 | REQ-022 | Lưu đa khung, trộn 30%, mở lại và so job thực tế | TEST NOT RUN · thủ công |
| FEAT-023 | REQ-023 | Tạo dự án TXT và nhập tay, dừng giữa câu rồi mở lại | Chia câu |
| FEAT-024 | REQ-024 | Thử AI, từ mới và câu hỗn hợp, xuất TXT rồi khôi phục | TEST NOT RUN · thủ công |
| FEAT-025 | REQ-025 | Ghép hai clip lệch FPS, kiểm tra kết quả bằng FFprobe | TEST NOT RUN · thủ công |
| FEAT-026 | REQ-026 | Thử RAM khả dụng thấp và đối chiếu trước sau khi áp dụng | TEST NOT RUN · thủ công |
| FEAT-027 | REQ-027 | Thử trong thư mục tạm, so hash input và cache chưa xong | TEST NOT RUN · thủ công |
| FEAT-028 | REQ-028 | Cuộn qua combobox và số, đổi ngôn ngữ và mở lại | TEST NOT RUN · thủ công |
| FEAT-029 | REQ-029 | Kiểm tra model đang có, đường dẫn thiếu và hủy tải | TEST NOT RUN · thủ công |
| FEAT-030 | REQ-030 | Dựng và chạy test mô phỏng, sau đó thử máy Windows sạch | Mô phỏng updater |
| FEAT-031 | REQ-031 | Kiểm tra không có nút upload hoặc job tự tải | TEST NOT RUN · thủ công |
| FEAT-032 | REQ-032 | Mở DB thử của phiên bản trước, xác nhận không mất bản ghi | TEST NOT RUN · thủ công |
| FEAT-033 | REQ-033 | Kiểm tra năm dòng đầu tập 13 và đối chứng mã sản phẩm, phần trăm | 3.1.5 đạt 5 trên 5, chờ UI |
| FEAT-034 | REQ-034 | Kiểm tra phạm vi nhập trong README, không tự động tải URL | TEST NOT RUN · thủ công |
| FEAT-035 | REQ-035 | tests/test_queue_flow.py | Đạt trên Linux |
| FEAT-036 | REQ-036 | tests/test_queue_flow.py | Đạt trên Linux |
| FEAT-037 | REQ-037 | tests/test_desktop.py | Đạt trên Linux |

## Kết quả 3.1.5

Linux, Python 3.12. Chạy `python scripts/check_features.py` để biên dịch và chạy 55 unittest cùng 22 pytest, 0 lỗi. Một kiểm thử Qt bị loại có chủ đích. Kiểm thử phương thức bằng đối tượng giả bao gồm lọc theo cờ, bỏ chọn nhóm và trả bảng gốc khi hoàn tác.

Dùng `python packaging/delta315/build.py BASE_ZIP UPDATE_EXE` và `python packaging/delta315/test.py BASE_ZIP UPDATE_EXE` với ZIP nguồn 3.1.4. Đạt 8 mô phỏng normal, partial, wrong, custom, BUSY, CANCEL, FAIL, REG. Không coi đây là thử trên Windows.

TEST NOT RUN · GUI Qt thực, Full Setup NSIS, Windows 10/11, dịch vụ có phí, phim nhiều giờ và phát giọng thật. Trước khi phát hành, trên bản sao 3.1.4 hãy thử cập nhật, mở lượt cũ, lọc transcript mới, xem riêng cờ, bỏ chọn, lưu, hoàn tác, lưu lại, mở lại và so từng ID, vai, mốc, văn bản với bản gốc. Thử lại bằng hai ngôn ngữ UI.


3.1.6 · tests/test_frames316.py kiểm tra checkpoint, cờ thiếu dòng, tiếng Anh và giữ cấu hình cũ. Mô phỏng SRT 12 và 13 với viet_rank.json của 3.1.5. Số câu cần đối chiếu lần lượt từ 150 xuống 16 và từ 181 xuống 91. Chưa thử trên video gốc và Windows.

### Kiểm tra bảo toàn qua từng PR

Chạy scripts/check_preservation.py --base BASE_SHA để đối chiếu ID và tên test đã có. Chạy scripts/check_features.py để kiểm thử hành vi, gồm test_frames316, test_preservation, test_split và test_portable của sách. Kiểm tra tên không phát hiện được mọi thay đổi trong thân test, vì vậy phải duyệt diff và xem kết quả chạy thật. Các test Qt và trường hợp thủ công vẫn cần kiểm tra riêng.


3.1.7 · Chạy scripts/check_features.py. Với PySide6 6.8.3 dùng QT_QPA_PLATFORM=offscreen và python -m pytest --noconftest tests/test_editor317.py. Thử xuất SRT có ID thưa, hoàn tác gộp, thay theo vị trí, nút di chuyển và duyệt gợi ý. TEST NOT RUN · Windows thật, đối chiếu âm thanh gốc.

3.1.8 · FEAT-007/008 · tests/test_import318.py chạy trong check_features. Chạy thêm QT_QPA_PLATFORM=offscreen python -m pytest --noconftest tests/test_import_ui318.py với LOCALAPPDATA tạm để kiểm tra hủy, nhập, xuất và VietCheck.

## Phase 5

`scripts/check_features.py` gồm thêm tests/test_baseline_ui.py và tests/test_narration_guard.py. Khi chủ ý đổi nhãn giao diện, cập nhật tests/baseline_surface.json trong cùng thay đổi và nêu rõ trong PR.

## Phase 6

Bộ test_qa_* nằm trong scripts/check_features.py. Phạm vi, lỗi còn lại và nguyên nhân: QA_REPORT.md.
