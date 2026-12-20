# Video Dubber Pro 2.2.20

Lưu dự án và đóng app trước khi cập nhật từ bản 2.2.6 đến 2.2.19.

Property hiển thị đồng thời năm chế độ. Cột tô màu là lựa chọn đang xem. Có thể đổi số tối đa của Custom để xem trước. Bấm Áp dụng mới lưu lựa chọn. Khôi phục Auto vẫn áp dụng ngay. Bảng trước và sau giữ nguyên bên dưới.

Số câu song song dự kiến theo từng bộ đọc dùng chung cho các vai A/B/C. VieNeu và Piper lấy số worker theo CPU và RAM. Local API, Edge TTS, Azure và Google dùng mức thấp hơn giữa giới hạn người dùng và ngân sách worker của máy. Tốc độ mạng, hạn mức nhà cung cấp và số câu còn lại có thể làm giảm mức thực tế. Không tự gọi dịch vụ để thử tốc độ.

Cài đặt và Giọng AI cùng hiển thị số worker tự tính cho hai bộ đọc local. Với dịch vụ, ô chỉnh giữ trần riêng và dòng bên dưới cho biết số dự kiến. Thông số về luồng ONNX mỗi worker chỉ dành cho VieNeu. Không tự đổi giọng hoặc chất lượng dự án.

Kiểm thử Qt ngoài màn hình trên Linux. Chưa chạy bộ cài Windows hay đo tốc độ trên máy thật. Mã nguồn không kèm runtime và mô hình lớn.
