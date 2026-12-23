# Hiệu năng — Phase 3

Máy đo: Linux, 2 nhân Xeon 2.60 GHz, 7,8 GB RAM, không GPU. Dữ liệu tổng hợp: video 640x360 30 fps H.264 + AAC,
mỗi 4 giây một câu, 2/5 số câu dài hơn khung nên phải tăng tốc. Giọng đọc là tín hiệu tạo sẵn, không chạy TTS/OCR/dịch.
Trước = main 3.1.8 (536782d). Sau = nhánh gồm cả thay đổi Phase 2. Chạy lại: `scripts/benchmark.py`.

| Kịch bản | Phút | Thời gian (s) | RAM đỉnh (MB) | Tệp tạm đỉnh (MB) |
|---|---:|---|---|---|
| Thường (mặc định, không chuẩn hóa đỉnh) | 1 | 3,7 → 2,7 | 112 → 136 | 41 → 31 |
| | 10 | 26,2 / 31,2 → 27,0 / 30,2 | 118 → 153 | 412 → 311 |
| | 30 | 98 → 83 | 133 → 153 | 1237 → 934 |
| | 60 | 201 → 178 | 149 → 155 | 2475 → 1869 |
| Chuẩn hóa đỉnh | 1 | 4,0 → 2,2 | 110 → 150 | 61 → 51 |
| | 10 | 33,1 / 34,9 → 30,3 / 31,9 | 116 → 153 | 614 → 513 |
| | 30 | 99 → 85 | 131 → 153 | 1843 → 1540 |
| | 60 | 193 → 172 | 148 → 154 | 3685 → 3080 |
| MP4 nhanh | 1 | 2,1 → 1,7 | 117 → 153 | 22 → 22 |
| | 10 | 19,8 / 20,9 → 8,9 / 11,7 | 128 → 173 | 225 → 225 |
| | 30 | 64 → 30 | 144 → 206 | 674 → 674 |
| | 60 | 125 → 58 | 162 → 219 | 1348 → 1348 |
| Mã hóa lại hình (CRF 23) | 1 | 9,0 → 8,5 | 150 → 151 | 54 → 44 |
| | 10 | 82 → 79 | 159 → 159 | 544 → 443 |

- Mọi cặp trước/sau: MD5 của âm thanh và hình đã giải mã trùng nhau.
- Hai số ở dòng 10 phút là hai lần chạy. Chênh giữa hai lần tới khoảng 30%, nên mức giảm nhỏ (khoảng 15% trở xuống) chưa chắc chắn.
  Các mốc còn lại chỉ đo một lần.
- Bước căn lời thoại ở 60 phút: 32 → 18 s (thường), 31 → 18 s (chuẩn hóa).
- CPU (trung bình trên 2 nhân): khoảng 52% → 56% (thường), 51% → 85–90% (nhanh).
- Đường thường: phần lớn thời gian (khoảng 156 s / 178 s ở 60 phút) là mã hóa AAC và lọc âm một luồng, chưa đổi.
- VRAM: không đo. requirements.txt dùng onnxruntime CPU, NMT chạy CPU, Qwen tích hợp chạy `-ngl 0`.
- Chưa đo: thời gian nạp model, TTS, OCR, dịch, Windows.

## Thay đổi

- `core/pool.py`: hàng đợi FFmpeg có giới hạn (tối đa 4, không quá số nhân). Máy được Auto xếp Low Memory: 2; người dùng chọn Low Memory: 1;
  Custom: theo giới hạn đã chọn.
- Căn lời thoại: tạo các bản tăng tốc song song.
- MP4 nhanh: mã hóa các đoạn AAC 300 giây song song; đoạn xong vẫn được lưu ngay. Khi Hủy, các đoạn đang chạy có thể
  kịp lưu thêm và được dùng lại.
- `gain.wav` ghi một kênh thay vì hai kênh giống nhau.
