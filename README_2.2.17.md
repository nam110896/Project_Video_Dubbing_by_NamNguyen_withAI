# Vietnamese Subtitle AI Dubber Pro 2.2.17

## Property • Cấu hình máy & AI Local

Đóng app sau khi tạm dừng/lưu dự án, sau đó chạy Update_2.2.17.exe (yêu cầu app nền đã cài, bản 2.2.6–2.2.16). Không đổi cấu trúc project và không xóa input/output.

1. Mở tab **Property**. Đợi thông tin phần cứng và runtime xuất hiện.
2. Xem CPU toàn máy, RAM trống, RAM/CPU tiến trình app chính, GPU NVIDIA (qua nvidia-smi khi có), driver, ổ đĩa, phiên bản runtime, provider ONNX, danh sách encoder FFmpeg và trạng thái hiện diện file mô hình.
3. Có thể mở Property trong lúc tác vụ đang chạy. Tải CPU/RAM cập nhật khoảng 3 giây khi tab được mở; GPU phụ thuộc thời gian phản hồi nvidia-smi. Các giá trị đỉnh chỉ tính mẫu đã quan sát trong tab, không phải toàn bộ tiến trình. CPU app chuẩn hóa theo tổng logical core; CPU/RAM app không bao gồm tiến trình FFmpeg hay local API bên ngoài. GPU là mức sử dụng toàn GPU, không phải riêng app. Nếu không đọc được, để trống; AMD/Intel hiện chỉ kiểm tra tên/driver trên Windows.
4. Khi app rảnh, vào Giọng AI chọn VieNeu-TTS hoặc Piper, chọn vai A và thông số rồi về Property, bấm Benchmark. Chạy 3 câu mẫu local bằng 1 worker, đo thời gian nạp model, tạo WAV, độ dài audio và hệ số tốc độ so với thời gian thực. Không sử dụng cache dự án và tự dọn WAV thử nghiệm. Có thể tạm dừng/stop qua cơ chế tác vụ; một lần suy luận đang chạy phải hoàn tất trước khi dừng. Không phải benchmark toàn phim hay nhiều worker.
5. Bấm Xuất báo cáo TXT hoặc Sao chép báo cáo. Báo cáo JSON dạng text chứa phần cứng, số liệu lúc lấy mẫu, cấu hình AI đang chọn, trạng thái job, bộ đếm TTS trong phiên và kết quả benchmark gần nhất. Không đính kèm đường dẫn, nội dung hội thoại, khóa API, tên máy, tài khoản hay logs. App không tự gửi.
6. Nên gửi hai báo cáo: một khi vừa mở app và một khi đang tạo giọng khoảng 2–5 phút. Thêm kết quả benchmark để so sánh thực tế.

Property không tự cài CUDA/PyTorch, không đổi backend đang sử dụng và không hứa tăng tốc giọng. Provider/encoder liệt kê không bảo đảm suy luận GPU thành công; benchmark hiển thị provider phiên ONNX nếu đọc được. PyTorch nằm ngoài runtime app có thể không được phát hiện. Việc cập nhật GPU thực tế cần số liệu phần cứng.

Kiểm thử Linux offscreen và Piper local. Chưa chạy bộ cài trực tiếp trên Windows; thông tin CIM/Windows API và GPU cần xác nhận trên máy đích. Nguồn đầy đủ của ứng dụng (không kèm runtime/models lớn) được đóng gói riêng.
