# Video Dubber Pro — Vietnamese Subtitle AI Dubber

**Tác giả:** Nam Nguyen  
**Phiên bản:** 3.0.2 · Windows 10/11 64-bit · Tiếng Việt / English

Ứng dụng desktop đọc phụ đề trực tiếp từ video, chỉnh sửa và dịch lời thoại, tạo giọng lồng tiếng bằng AI cục bộ, ghép MP4 và đọc sách. Dùng các chế độ offline khi đã cài đủ model. Không yêu cầu tài khoản Drive.

## 1. Chọn cách sử dụng

| Bạn muốn | Cách thực hiện |
| --- | --- |
| Chỉ sử dụng phần mềm | Cài Full Setup (mục 2). Không cần Python. |
| Chạy hoặc chỉnh sửa code | Clone repo, chuẩn bị runtime và chạy `main.py` (mục 3). |
| Tạo bộ cài hoàn chỉnh trên máy Windows | Build Full Setup từ mã nguồn và runtime đã xác minh (mục 4). |

**Cấu hình:** Windows 10/11 x64, RAM 8 GB có thể dùng Low Memory trong Property → Auto Optimize; 16 GB trở lên phù hợp hơn với phim dài. Nên dự trù ít nhất 10 GB trống để cài, build và thử nghiệm, cộng thêm dung lượng video / dự án. GPU không bắt buộc cho chế độ CPU.

## 2. Cài đặt Full Setup

Mở [GitHub Releases](https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI/releases). Bộ cài v3.0.2 đã tạo và kiểm tra cấu trúc bên trong. Khi chưa thấy các Assets trên GitHub, hãy lấy đúng các file bên dưới từ chủ dự án. **Không dùng Source code.zip như bộ cài Full Setup.**

### Tải bộ cài chia làm ba phần

- `VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.7z.001` (400 MiB)
- `VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.7z.002` (400 MiB)
- `VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.7z.003` (172 MiB)
- `VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.sha256.txt` (checksum)

1. Cài [7-Zip](https://www.7-zip.org/) và tải cả ba phần vào **cùng một thư mục**. Không đổi tên file.
2. Kiểm tra SHA-256 theo [bảng checksum](releases/v3.0.2/SHA256SUMS.txt). Trên Windows PowerShell, chạy `Get-FileHash .\VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.7z.* -Algorithm SHA256`.
3. Nhấp phải file `.001` → 7-Zip → Extract Here. Không cần giải nén riêng `.002` hoặc `.003`.
4. Kiểm tra SHA-256 của file EXE vừa giải nén trùng bảng checksum, rồi chạy `VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.exe`.
5. Mở Video Dubber Pro từ Start Menu, kiểm tra phiên bản 3.0.2 trong ứng dụng.

Full Setup chứa runtime Windows, FFmpeg/FFprobe, các model OCR và giọng offline đi kèm, không cần cài bản cũ. Vài model tùy chọn như Qwen/GGUF, giọng Anh hoặc tách nền có thể cần tải riêng ở tab AI. Nếu đã cài phiên bản tương thích 2.2.6–3.0.1 có SQLite, có thể dùng Update 3.0.2 thay cho Full Setup khi có sẵn. Trước khi cập nhật, tạm dừng mọi job, chờ lưu, sao lưu dự án và đóng app.

Vị trí cài mặc định: `%LOCALAPPDATA%\Programs\VietnameseSubtitleAIDubberPro`.

## 3. Clone và chạy code trên máy local

### 3.1 Công cụ cần cài

- [Git for Windows](https://git-scm.com/download/win)
- [Python 3.12 x64](https://www.python.org/downloads/) (chọn Python Launcher)
- [7-Zip](https://www.7-zip.org/) để giải nén Full Setup.
- [NSIS](https://nsis.sourceforge.io/Download) nếu muốn build installer ở mục 4.

Repo chỉ lưu mã nguồn và tài liệu model, không chứa đầy đủ runtime và các model lớn. Để chạy tính năng AI offline đầy đủ, cần Full Setup đã giải nén ở mục 2 hoặc bản cài tương ứng. Nếu repo còn ở chế độ Private, đăng nhập GitHub bằng tài khoản được cấp quyền trước khi clone.

### 3.2 Clone và cài thư viện Python

Mở PowerShell trong thư mục muốn chứa repo:

```powershell
git clone https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI.git
cd Project_Video_Dubbing_by_NamNguyen_withAI
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Không cần activate môi trường ảo. Cài thư viện qua pip cần internet; phần xử lý offline sau khi chuẩn bị model không cần internet.

### 3.3 Chuẩn bị FFmpeg và model

**Cách A — chưa cài app:** giải nén ba phần Full Setup như mục 2, đặt EXE tại `C:\Installer\` (hoặc thay bằng đường dẫn thực tế). Script đọc installer, không chạy installer, đối chiếu SHA-256 của EXE và từng model trong manifest rồi chỉ chép `bin/`, `models/`, `notices/` vào repo.

```powershell
$base = "C:\Installer\VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.exe"
$hash = "1af6e26d142bcc9e69e50329e0eb08fa2d2d51f1f4463482a4776cd3647a236f"
$seven = "C:\Program Files\7-Zip\7z.exe"
.\.venv\Scripts\python.exe scripts/prepare_runtime.py --installer $base --sha256 $hash --seven $seven
```

**Cách B — đã cài Full Setup 3.0.2:** dùng lại runtime đang có, không cần giải nén lần nữa.

```powershell
$app = "$env:LOCALAPPDATA\Programs\VietnameseSubtitleAIDubberPro"
.\.venv\Scripts\python.exe scripts/prepare_runtime.py --installed-app $app
```

Đổi biến `$app` nếu cài ở vị trí khác. Không sao chép thư mục dữ liệu người dùng, video, credential hoặc voice cache. Kiểm tra nhanh:

```powershell
.\bin\ffmpeg.exe -version
.\.venv\Scripts\python.exe -c "from config.settings import verify; print(verify())"
```

### 3.4 Chạy chương trình để phát triển

```powershell
.\.venv\Scripts\python.exe main.py
```

Chạy cũ kiểu tab: thêm `--classic`. Để cách ly dữ liệu thử nghiệm với app đang cài, mở một PowerShell mới, đặt `$env:LOCALAPPDATA = "$PWD\.work\test-data"` trước khi chạy. Chỉ thay đổi trong cửa sổ đó. Không mở nhiều instance trên cùng project. Khi muốn lấy cập nhật: đóng app, chạy `git pull` rồi cài lại requirements nếu có thay đổi. Không xóa model hoặc dự án để cập nhật code.

## 4. Build ứng dụng và installer trên Windows

### 4.1 Full Setup hoàn chỉnh (cách đã dùng cho 3.0.2)

Clone repo như mục 3.2, cài Python 3.12, 7-Zip và NSIS. Dùng Full Setup đã xác minh ở mục 2 làm **runtime nền**, kết hợp các module Python trong checkout hiện tại. Cách này không cần cài lại app nền và không đóng gói dữ liệu cá nhân. Nó tái sử dụng Windows launcher và model tương thích, không tải lại hàng trăm MB thư viện.

Cần giữ runtime đã có nếu chỉ sửa mã nguồn. Nếu đổi Python, Qt, ONNX Runtime hoặc model, phải xây dựng/xác minh runtime nền mới trước; script không tự tạo model từ repo. Đổi tên/chuyển bộ cài đã build trong `dist/` sang thư mục khác trước khi chạy lại để tránh ghi đè.

```powershell
$base = "C:\Installer\VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.exe"
$hash = "1af6e26d142bcc9e69e50329e0eb08fa2d2d51f1f4463482a4776cd3647a236f"
$seven = "C:\Program Files\7-Zip\7z.exe"
$nsis = "C:\Program Files (x86)\NSIS\makensis.exe"
py -3.12 packaging/assemble_from_full.py $base --base-sha256 $hash --check-only
py -3.12 packaging/assemble_from_full.py $base --base-sha256 $hash --seven $seven --makensis $nsis
```

Đổi các đường dẫn công cụ nếu cài tại vị trí khác. Script xác minh checksum nền và model, ghép code hiện tại vào runtime, chạy NSIS rồi giải nén bộ cài để đối chiếu từng tệp. Kết quả:

- `dist/VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.exe`
- `dist/VietnameseSubtitleAIDubberPro_Full_Setup_3.0.2.sha256.txt`

EXE vừa tạo có thể có SHA khác EXE phát hành vì nội dung/metadata build thay đổi. Test trên Windows trước khi phân phối. Nếu muốn rebuild chỉ từ dependency wheel mà không có bộ cài nền, cần cung cấp model, bin, notices và dựng launcher/runtime tương thích; các script PyInstaller/Inno Setup cũ chỉ để tham khảo, chưa xác minh cho clean build 3.0.2 và updater có thể không tương thích với launcher khác.

### 4.2 Gói cập nhật nhỏ (cho bản đã cài)

```powershell
py -3.12 packaging/build_update_302.py --makensis "C:\Program Files (x86)\NSIS\makensis.exe" --source-zip
```

Kết quả ở `dist/`: Update EXE và ZIP mã nguồn đã track trong Git. Update không thay thế Full Setup, không chứa runtime/model. Chỉ dùng với bản nền tương thích.

### 4.3 Kiểm thử

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv\Scripts\python.exe -m pytest -q tests/test_cleaning302.py tests/test_release33.py tests/test_release35.py tests/test_modes301.py tests/test_queue30.py tests/test_process15.py
```

Nên dùng dữ liệu thử riêng, không chạy test trên project đang xử lý. Các bài test cần model/FFmpeg sẽ bỏ qua hoặc báo thiếu nếu môi trường chưa đủ. Với 3.0.2, lượt hồi quy gần nhất trên Linux Python 3.12 đạt 33, bỏ qua 11; các lượt trước đạt 34/34 và 18/18 ở các nhóm có giao nhau. Bộ Full Setup đã đối chiếu 3.204 tệp; chưa smoke-test trực tiếp trên Windows, chưa benchmark trên máy 8/16 GB hoặc chạy Qwen thật với phim nhiều giờ.

## 5. Sử dụng ứng dụng

### Video và hàng đợi

1. Dashboard → Create Project → Video Dubbing → Mở video. Mặc định lấy 25% dưới khung hình; chỉnh vùng OCR và vùng tránh watermark, intro/outro nếu cần.
2. Chọn OCR cục bộ Việt đa khung (hoặc ngôn ngữ khác), tần suất quét. Có thể nhập TXT/SRT có sẵn.
3. Biên tập: Thanh lọc, Rà soát OCR, tìm/thay thế hàng loạt, sort thời gian hoặc điểm OCR. Kiểm tra bản thoại trước khi tạo giọng.
4. Giọng AI: chọn VieNeu-TTS/Piper offline, kiểm tra giọng và số luồng. Điều chỉnh tốc độ tối đa 1.35×; lời dài có thể chồng nhẹ thay vì làm mất nội dung.
5. Xuất: Nhanh giữ hình gốc khi tương thích, chỉnh âm gốc 0–100% và giọng Việt 100%; Bình thường dùng thông số Trộn âm. Chọn nơi xuất.

| Chế độ Dashboard | Kết quả |
| --- | --- |
| Auto Process | OCR → transcript → AI kiểm tra → giọng → MP4 |
| OCR → TXT | Quét OCR + thanh lọc, lưu transcript |
| OCR → TXT → AI | Quét và kiểm tra transcript bằng AI, chưa tạo giọng |
| Voice → MP3 | Tạo MP3 đã căn theo timeline từ transcript |
| Voice → MP4 | Ghép video với bản giọng đã chọn hoặc MP3 có sẵn |

Chọn tác vụ → Add to Queue. Run FIFO chạy tuần tự, Run now chạy khi máy rảnh. Tạo hàng loạt để thêm nhiều video. Edit → Save to Queue lưu cấu hình mới của job; Resume giữ checkpoint và cấu hình cũ. Lỗi có chi tiết để xử lý. Tạm dừng và chờ lưu trước khi đóng app; Skip chuyển lượt, Stop after current ngừng sau lượt hiện tại, Cancel hủy lượt đã chọn. Remove chỉ gỡ khỏi queue. Cài đặt chung và thông số mỗi dự án được lưu độc lập; nút Chạy theo Cài đặt trong Đọc chữ dùng các bước tùy chọn trong Cài đặt.

Nếu ghép MP3 bên ngoài, chỉ xác nhận ghép nhanh khi đã căn đúng phim; sai lệch thời lượng tối đa 0,3 giây. Đặt `.timing.json` cạnh MP3 nếu có. Nếu thiếu Inst HQ 3, chọn Basic/Nhanh hoặc nhập model tách nền. Lượt lỗi có thể tự thử lại theo cấu hình (mặc định 3 lần, chờ 20 giây; lỗi cấu hình hoặc dừng chủ động không tự retry).

### Thanh lọc V2 (3.0.2)

Có sẵn 860 quy tắc, 42 quy tắc có thể tự sửa khi đủ điều kiện. Biên tập → Thanh lọc → Xem trước thanh lọc để xem/sửa/gộp/xóa dòng. Với câu trùng đã xác nhận, chọn **Giữ câu sau ở mốc đầu**.

| Chế độ | Hành vi |
| --- | --- |
| An toàn | Chuẩn hóa Unicode, cảnh báo và loại dòng trống thật |
| Cân bằng | Sửa lỗi đủ điều kiện, gộp OCR liên tục trùng chính xác, cảnh báo trường hợp rủi ro |
| Chuyên sâu | Cân bằng + AI cục bộ rà soát đoạn nghi vấn |

Cài đặt → Thanh lọc V2 → Cập nhật dữ liệu Thanh lọc: nhập Excel, hoặc TXT dạng `chữ sai = chữ đúng`; học từ cặp transcript gốc và đã sửa. Duyệt mẫu mới làm gợi ý; chỉ bật tự động khi có ít nhất hai nguồn dự án độc lập và không xung đột từ bảo vệ. Có backup, tên riêng và snapshot quy tắc theo job. Không tự thực thi regex do người dùng nhập, xóa câu có nghĩa hay cắt thoại chỉ vì dài. Phần OCR → TXT chỉ chạy Python; các workflow có AI cần model kiểm tra đã cài.

### Đọc sách

Create Project → Book Reading; nhập TXT hoặc dán văn bản. Lọc văn bản → Process Transcript; sửa bảng và chọn nhiều dòng liên tiếp để gộp tối đa 15 chữ. Chọn giọng vai A và giọng Anh ở Giọng AI. Cập nhật từ điển phát âm để đọc tiếng Anh/tên riêng. Tạo giọng và xuất MP3 hoặc thêm vào FIFO; tạm dừng, Resume khi lỗi. Thư mục sách chứa transcript.txt, book.json, Runs, Voices và bản MP3; kiểm tra file .skipped.txt nếu thiếu đoạn. Không dọn cache khi còn lượt dở.

## 6. Dữ liệu, bảo mật và dọn dẹp

- Project video: `%LOCALAPPDATA%\VietDubPro\Studio21\Projects\project-<tên phim>`. Đọc sách: `SachA_read_project` hoặc `user_read_project`.
- Queue: `Studio21\Queue\queue.db`. Từ điển Thanh lọc: `Studio21\Dictionary\Cleaning\rules.json` và Backups. Dự án lưu transcript, voice cache, snapshot và báo cáo Thanh lọc.
- Muốn chuyển máy: tạo thư mục dự án portable, tạm dừng, chép nguyên folder gồm Media, State, Voices, Output và mở trên máy có cùng model. Queue là dữ liệu riêng từng máy.
- **Quét sạch / Vệ sinh bộ nhớ**: xem và xác nhận các output/cache cần xóa. Giữ input và các bản xuất cần dùng; sao lưu trước khi dọn. Không xóa dự án đang chạy.
- OCR và giọng cục bộ có thể offline; dịch hoặc TTS online tùy chọn gửi nội dung tới nhà cung cấp. Không commit credential, file phim, cache, dữ liệu cá nhân hoặc model/runtime lớn. Giữ giấy phép của thư viện, model và nội dung nguồn.

## 7. Cấu trúc và phát hành

| Thư mục | Chức năng |
| --- | --- |
| `app/` | Giao diện PySide6, Dashboard, Queue, Biên tập |
| `core/` | OCR, Thanh lọc, dịch, timeline, audio, MP4 |
| `tts/`, `vieneu/`, `vieneu_utils/` | Tạo giọng |
| `config/`, `assets/` | Cài đặt và giao diện |
| `scripts/`, `packaging/` | Chuẩn bị runtime, build installer Windows |
| `models/` | Tài liệu và model cục bộ (trọng số lấy từ bộ cài) |
| `tests/` | Kiểm thử |
| `releases/` | Checksum và file cũ cần cho quy trình build |

Chỉ tạo Full Setup mới khi chuẩn bị phát hành. Sau khi build, smoke-test trên Windows 10/11 rồi tạo tag/release và tải bộ cài lên **GitHub Releases → Assets** (không thêm phân vùng .7z hay EXE lớn vào Git history). Có thể dùng 7-Zip chia file bằng `7z a -t7z -mx=0 -v400m <tên>.7z <Full_Setup.exe>`; tạo SHA-256 cho cả EXE và ba phần. Các README lịch sử đã được gộp tại đây; có thể xem lại phiên bản trước trong Git history. Giữ AGENTS.md, skill nhúng và tài liệu/giấy phép model vì chúng phục vụ phát triển hoặc chạy ứng dụng.
