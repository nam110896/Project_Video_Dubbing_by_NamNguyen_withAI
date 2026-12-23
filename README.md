# Video Dubber Pro — Vietnamese Subtitle AI Dubber

**Tác giả:** Nam Nguyen  
**Phiên bản mã nguồn:** 3.1.12 · Windows 10/11 64-bit · Tiếng Việt / English

Ứng dụng desktop đọc phụ đề trực tiếp từ video, chỉnh sửa và dịch lời thoại, tạo giọng lồng tiếng bằng AI cục bộ, ghép MP4 và đọc sách. Dùng các chế độ offline khi đã cài đủ model. Không yêu cầu tài khoản Drive.

## Nâng cấp và bảo toàn tính năng

[Prompt dùng lại](docs/UPDATE_PROMPT.md) · [Quy trình cập nhật](docs/UPDATE_PLAN.md) · [Các tính năng cần giữ](docs/FEATURE_INVENTORY.md) · [Kiểm thử](docs/TEST_MATRIX.md)

## Chưa phát hành · Ổn định và hiệu năng

- Tạo lại giọng cho một câu thì video dùng đúng giọng mới. Giọng im lặng bị coi là lỗi.
- Căn tốc độ thoại chạy song song có giới hạn, theo chế độ hiệu năng (Low Memory dùng 1-2 tiến trình).
- Hàng đợi hiện tổng thời gian chạy và có nút **Giọng đã xong → thêm lượt MP4**.
- App báo khi thiếu thành phần cài đặt và nhớ thư mục xuất đã chọn.
- Chưa thử trên Windows. Chi tiết: [backlog](docs/BACKLOG.md), [QA](docs/QA_REPORT.md), [hiệu năng](docs/PERFORMANCE_PHASE3.md).

Chạy kiểm thử (Python 3.12):

    pip install -r requirements.txt -r requirements-dev.txt
    python scripts/check_features.py

Cập nhật từ 3.1.8 đến 3.1.11 lên 3.1.12: `python packaging/build_update_3112.py` (cần NSIS). Lưu dự án, đóng app rồi chạy file `.exe`; mã cũ được sao lưu vào `backup_before_3.1.12`.

## 3.1.11 · Thay bằng khoảng trắng hoặc để trống, sắp xếp Xem trước thanh lọc

- **Tìm và thay thế** (cập nhật ở 3.1.12): để trống ô thay để bỏ đúng cụm từ đang tìm, phần còn lại của câu giữ nguyên. Gõ một dấu cách để thay bằng khoảng trắng. Dòng chỉ bị xóa khi không còn chữ nào, và app hỏi lại trước khi xóa.
- **Xem trước thanh lọc**: nhấp tiêu đề **Áp dụng** để đưa các dòng Cần duyệt lên đầu. STT, Bắt đầu, Vai, OCR và Điểm giống cũng sắp xếp được. Chọn một dòng rồi nhấp **Bắt đầu** để xem các câu xung quanh.

## 3.1.10 · Thanh lọc, Tìm và thay thế

- **Thanh lọc** gom các lần đọc của cùng một câu dù có dòng nhiễu xen giữa. Câu còn nghi ngờ được giữ và ghi “Cần duyệt” kèm điểm giống, thời gian và lý do.
- **Tìm và thay thế**: Tìm chỉ định vị. Dòng vừa sửa bị bộ lọc ẩn sẽ được báo, kèm nút **Hiện dòng vừa sửa**.
- **Biên tập**: nhấp tiêu đề **STT** hoặc **Bắt đầu** để về thứ tự thời gian. Nhấp chuột phải tiêu đề **OCR** để lọc theo độ tin cậy.

## 3.1.8 · Nhập Transcript

Trong Biên tập, chọn **Nhập Transcript** hoặc **Dán transcript**, rồi chọn đúng loại.

- SRT, TXT VietDub theo khối, WebVTT và YouTube tạo bảng mới. Kiểm tra tên video, tệp, vai và thời gian trước khi áp dụng.
- TXT Timeline dùng một mốc mỗi dòng. Khi đã có bảng, chỉ sửa đúng mốc khớp. Khi bảng trống, tạo bảng từ mốc trong tệp.
- TXT từng câu cần số dòng bằng số hàng hiện có. VietCheck dùng kết quả AI theo ID và có bước duyệt riêng.
- Với tệp AI trả về dạng .srt có nhãn [Vai A], chọn SRT. Nhãn được tách khỏi nội dung đọc.

Dựng gói cập nhật bằng `python packaging/build_update_318.py` với NSIS. Sao lưu dự án và đóng app trước khi chạy.

## 3.1.7 · Biên tập và rà soát câu trùng

Nếu gặp lỗi 0xc000007b khi mở bản cập nhật, dùng gói 3.1.7 NSIS được tạo bằng `packaging/build_update_317.py`.

Sao lưu dự án rồi đóng app 3.1.6 trước khi chạy bản cập nhật nhỏ. Giữ ID gốc trong dự án và TXT dùng cho AI. SRT xuất ra đánh số liên tục. Cột STT theo thứ tự thời gian, nên khi sắp xếp theo OCR hoặc ẩn dòng có thể thấy số không liền nhau. Khôi phục Timeline và bỏ lọc để xem đủ bảng.

Trong Biên tập, mở **Tìm và thay thế…**, nhập từ, chọn phạm vi rồi bấm **Tìm tất cả**. Dùng **Tìm tiếp** để chọn từng vị trí trước khi **Thay một**. **Thay tất cả đã tích** áp dụng cho toàn bộ vị trí trong các dòng đã đánh dấu. Ô thay thế trống sẽ xóa cụm tìm được nếu câu vẫn còn nội dung. Có thể dùng danh sách TXT hoặc hoàn tác.

Vào **Thanh lọc → Cân bằng → Xem trước thanh lọc**, bật gộp trùng. Kiểm tra **Chỉ dòng gộp** và **Cặp giống ≥70% cần duyệt**. Chọn dòng và **Dùng gợi ý đã chọn** nếu phù hợp. Bỏ tích để giữ các câu nguồn. Khi chạy tự động, app không tự áp dụng phần gợi ý chưa duyệt. Lượt cũ dùng cấu hình đã lưu.

Đổi model ở **Cài đặt → AI chuyên sâu**. Cấu hình giọng Anh cho sách và cài Piper tại **Thử giọng**.

## 3.1.6 · Thanh lọc trước đối chiếu

Cài bản cập nhật nhỏ trên 3.1.5 sau khi lưu dự án và đóng ứng dụng. Chọn Việt • Đa khung, bật lọc nhiễu và gộp trùng, nhấn Quét phụ đề + Thanh lọc. Auto Process và FIFO mới áp dụng cùng thứ tự khi bật Thanh lọc trước AI. Tác vụ cũ giữ cấu hình đã lưu. Muốn áp dụng cho phim cũ, tạo lượt quét mới sau khi sao lưu. Không cần hủy lượt cũ.

## Bản thử 3.1.5

Sao lưu dự án và đóng ứng dụng. Gói cập nhật nhỏ trong packaging/delta315 chỉ dùng cho bản 3.1.4 ở vị trí mặc định. Chưa kiểm thử trực tiếp trên Windows.

Trong **Biên tập → Thanh lọc → Xem trước thanh lọc**, chọn **Nhiễu và cụm đa nghĩa**. Đối chiếu ảnh trước khi sửa hay xóa. Bỏ dấu chọn để giữ nhóm gốc. Sau khi áp dụng, dùng **Hoàn tác** ngay trong Biên tập và lưu lại dự án. Các cờ mới giữ nguyên lời thoại trong Auto Process, nên hãy duyệt trước khi tạo giọng nếu cần loại nhiễu. Lượt cũ tiếp tục theo cấu hình đã lưu.

Xem [kế hoạch](docs/RECOVERY_PLAN.md) và [kết quả](docs/REGRESSION_REPORT.md). Chạy kiểm thử bằng `python scripts/check_features.py`.

## Cập nhật 3.1.4

Lưu dự án và đóng bản 3.1.3 đã cài ở vị trí mặc định trước khi chạy VietnameseSubtitleAIDubberPro_Update_3.1.4.exe.

Trong Biên tập, chọn Thanh lọc → Cân bằng → Xem trước thanh lọc. Có thể tắt riêng bước xóa nhiễu hoặc gộp trùng. Bỏ dấu chọn để giữ toàn bộ nhóm gốc. Chú ý kiểm tra số đứng riêng, tên nhân vật và câu lặp có chủ ý. Chế độ An toàn ưu tiên giữ lời thoại. Chế độ Chuyên sâu dùng thêm AI để rà soát.

Các lượt quét, Auto Process và dự án mới thêm vào hàng đợi dùng chung quy tắc. Tác vụ đã lưu dùng cấu hình tại lúc tạo. Để áp dụng cho phim cũ, mở transcript trong Biên tập và chạy Thanh lọc trước khi tạo lại giọng. Giữ bản sao nếu đã có giọng được căn theo transcript cũ.

    python packaging/delta314/build.py ../VideoDubberPro_Source_Code_3.1.3.zip Update314.exe
    python packaging/delta314/test.py ../VideoDubberPro_Source_Code_3.1.3.zip Update314.exe

## Cập nhật 3.1.3

Đóng bản 3.1.2 cài ở vị trí mặc định và chạy VietnameseSubtitleAIDubberPro_Update_3.1.3.exe. Vào **Thử giọng → English sample → Nghe thử** để nghe “Hello, welcome to the app!”. Bấm **Câu mẫu Việt** để quay lại tiếng Việt. Chọn mẫu chỉ thay đổi phần nghe thử. Dùng nút áp dụng cho vai hoặc mặc định nếu muốn lưu giọng đã chọn.

    python packaging/delta313/build.py ../VideoDubberPro_Source_Code_3.1.2.zip Update313.exe
    python packaging/delta313/test.py ../VideoDubberPro_Source_Code_3.1.2.zip Update313.exe

## Cập nhật 3.1.2

Đóng ứng dụng và chạy VietnameseSubtitleAIDubberPro_Update_3.1.2.exe trên bản 3.1.1 cài ở vị trí mặc định. Vào **Thử giọng → Tải và cài giọng Anh → Tải và cài tự động**. Ứng dụng tải Piper Lessac Medium (~63 MB), kiểm tra SHA-256 của model và thử tạo âm thanh. Chọn English và Piper cho video. Trong Đọc sách, chọn Piper cho các đoạn tiếng Anh. Nếu mạng bị chặn, bấm **Hướng dẫn và cài từ máy**. Có thể tải hai tệp trên máy khác rồi chép vào cùng thư mục. Cài trước khi chạy FIFO để hàng đợi không cần chờ thao tác.

    python packaging/delta312/build.py ../VideoDubberPro_Source_Code_3.1.1.zip Update312.exe
    python packaging/delta312/test.py ../VideoDubberPro_Source_Code_3.1.1.zip Update312.exe

## Cập nhật 3.1.1

Lưu dự án, đóng ứng dụng rồi chạy VietnameseSubtitleAIDubberPro_Update_3.1.1.exe trên máy Windows x64 đã cài 3.1.0 tại vị trí mặc định.

Khi transcript dài hơn video, kiểm tra tên hai tệp và thời lượng trong cửa sổ nhập. Nếu chọn nhầm, hãy chọn lại tệp. Nếu video là đoạn cắt, nhập mốc bắt đầu của đoạn trong bản ghi gốc. Giữ 00:00:00,000 nếu video bắt đầu từ đầu bản ghi. Chọn **Xem trước đoạn khớp** và kiểm tra lời thoại trước khi áp dụng. Các dòng ở hai biên được giới hạn thời gian và đánh dấu để duyệt. Tệp gốc được giữ nguyên.

    python packaging/delta311/build.py ../VideoDubberPro_Source_Code_3.1.0.zip Update311.exe
    python packaging/delta311/test.py ../VideoDubberPro_Source_Code_3.1.0.zip Update311.exe

## Cập nhật 3.1.0

Lưu dự án và đóng app trước khi chạy VietnameseSubtitleAIDubberPro_Update_3.1.0.exe. Gói delta dành cho 3.0.5 cài ở vị trí mặc định trên Windows x64. Gói kiểm tra mã cũ và tạo thư mục backup_305_... trong thư mục cài. Gói không cài thêm giọng hay model.

1. Mở video, vào **Biên tập → Nhập Transcript** để đọc TXT, SRT hoặc VTT tải từ Drive. Để nhập từ YouTube, sao chép transcript kèm mốc thời gian trên web, chọn **Dán transcript** và nhấn Ctrl+V. App không tự truy cập URL. So sánh tên video, tên file, số tập và thời lượng. Xem trước rồi mới áp dụng. Tên giống nhau không đảm bảo nội dung khớp.
2. Với VTT chồng thời gian, app rút mốc kết thúc đến mốc tiếp theo nếu cần, cắt phần lặp khớp từ ba từ ở ranh giới và gắn cờ để duyệt. YouTube dùng mốc tiếp theo làm điểm kết thúc, đoạn cuối ước tính theo số từ và giới hạn của video. Bản nguồn nằm trong Transcript của dự án, trong State/Transcript với dự án di động.
3. **Dịch thuật** cho phép chọn nguồn, đích, model và phạm vi. NMT dùng các cặp sẵn có sang tiếng Việt. Google Cloud dùng khóa đã lưu. Google Web cần mạng và có thể bị giới hạn. Qwen chạy tại máy. Chọn **So sánh bản dịch** để xem hoặc khôi phục hai cột của lần dịch gần nhất.
4. **Giọng AI → Language** chuyển Vietnamese hoặc English. Với tiếng Anh, cài en_US-lessac-medium.onnx cùng tệp .onnx.json bằng nút Cài giọng Anh hoặc chọn dịch vụ đã cấu hình. Google TTS dùng tài khoản dịch vụ riêng. Giọng Azure và Google trả phí cần xác nhận thủ công. Đọc sách dùng vai A. Chế độ Auto giữ câu hỗn hợp trong một hàng tối đa 15 từ, tách khi phát âm.
5. Hai chế độ Queue mới là Transcript → Translate và Transcript → Translate → MP4. Cần bảng thoại có sẵn. Chọn ngôn ngữ và model khi thêm vào Queue. Kiểm tra giọng và xác nhận dịch vụ dịch online trước khi chạy. Các lô dịch xong được lưu để dùng lại khi thử lại cùng cấu hình. Khi sửa bảng sau khi thêm hàng đợi, dùng Edit → Save to Queue.

Bản EXE delta có thể dựng trên Linux x86-64 với Python, GCC và binutils. Chạy từ thư mục gốc mã nguồn.

    python packaging/delta310/build.py ../VideoDubberPro_Source_Code_3.0.5.zip Update310.exe
    python packaging/delta310/test.py ../VideoDubberPro_Source_Code_3.0.5.zip Update310.exe

Kiểm thử mô phỏng dùng mã máy của gói vừa tạo với hàm Windows giả lập trên Linux. Chỉ dùng trình thử này cho gói do bạn tự biên dịch. Xem TEST_3.1.0.txt về phạm vi đã kiểm tra.

## Cập nhật 3.0.5

- Từ bản 3.0.4, lưu dự án và đóng app trước khi chạy EXE cập nhật. Nếu tự xây dựng từ mã nguồn, dùng python packaging/build_update_305.py với NSIS.
- Trong Dịch sang tiếng Việt hoặc AI Translation Lab, chọn Google Cloud rồi nhập khóa một lần. Bấm Lưu khóa hoặc xác nhận dịch. Cả hai nơi dùng chung khóa trong Windows Credential Manager của người dùng hiện tại. Ô hiện ***** khi có khóa. Để đổi, nhập khóa mới và lưu. Quên khóa xóa bản lưu trên máy. Khi kho khóa không khả dụng, app thông báo và chỉ giữ khóa trong phiên. Xác nhận dịch trả phí vẫn được yêu cầu.
- Khi FIFO đang chạy, tạo dự án khác, nhập transcript, chọn Thanh lọc và Add to Queue. Xem trước cục bộ ở chế độ An toàn hoặc Cân bằng. Nếu đang chọn Chuyên sâu, có thể xem trước bằng Cân bằng và giữ cấu hình Chuyên sâu trong hàng đợi.
- Cài đặt → Language chuyển giao diện dự án và Dashboard. Tên model và nội dung dự án được giữ nguyên.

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

Full Setup chứa runtime Windows, FFmpeg/FFprobe, các model OCR và giọng offline đi kèm, không cần cài bản cũ. Vài model tùy chọn như Qwen/GGUF, giọng Anh hoặc tách nền có thể cần tải riêng ở tab AI. Nếu đã cài phiên bản tương thích 2.2.6–3.0.2 có SQLite, có thể dùng Update tương thích thay cho Full Setup khi có sẵn. Trước khi cập nhật, tạm dừng mọi job, chờ lưu, sao lưu dự án và đóng app.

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

- `dist/VietnameseSubtitleAIDubberPro_Full_Setup_3.1.7.exe`
- `dist/VietnameseSubtitleAIDubberPro_Full_Setup_3.1.7.sha256.txt`

EXE vừa tạo có thể có SHA khác EXE phát hành vì nội dung/metadata build thay đổi. Test trên Windows trước khi phân phối. Nếu muốn rebuild chỉ từ dependency wheel mà không có bộ cài nền, cần cung cấp model, bin, notices và dựng launcher/runtime tương thích; các script PyInstaller/Inno Setup cũ chỉ để tham khảo, chưa xác minh cho clean build 3.0.2 và updater có thể không tương thích với launcher khác.

### 4.2 Gói cập nhật nhỏ (cho bản đã cài)

```powershell
py -3.12 packaging/build_update_317.py --makensis "C:\Program Files (x86)\NSIS\makensis.exe" --source-zip
```

Kết quả ở `dist/`: Update EXE và ZIP mã nguồn đã track trong Git. Nếu dùng ZIP mã nguồn không có thư mục .git, bỏ tham số `--source-zip`. Update không thay thế Full Setup, không chứa runtime/model. Chỉ dùng với bản nền tương thích.

### 4.3 Kiểm thử

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv\Scripts\python.exe -m pytest -q tests/test_cleaning302.py tests/test_release33.py tests/test_release35.py tests/test_modes301.py tests/test_queue30.py tests/test_process15.py
```

Kiểm thử nhanh Queue không cần Qt/model: `python -m unittest discover -s tests -p test_queue303_store.py`.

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
| Transcript → MP3 → MP4 | Tạo giọng từ bảng transcript có sẵn, lưu MP3 và .timing.json, rồi xuất MP4 theo cài đặt. Không OCR, duyệt AI hay xuất lại transcript |
| Voice → MP4 | Ghép video với bản giọng đã chọn hoặc MP3 có sẵn |

Chọn tác vụ → Add to Queue. Với Transcript → MP3 → MP4 (3.0.3), mở video/dự án có transcript hoặc nhập TXT/SRT trong Biên tập, chọn giọng và chế độ xuất; không cần chọn MP3 có sẵn. Tác vụ lưu mốc tiếp tục và dùng lại đoạn giọng đã tạo. Run FIFO chạy tuần tự, Run now chạy khi máy rảnh. Tạo hàng loạt để thêm nhiều video. Edit → Save to Queue lưu cấu hình mới của job; Resume giữ checkpoint và cấu hình cũ. Lỗi có chi tiết để xử lý. Tạm dừng và chờ lưu trước khi đóng app; Skip chuyển lượt, Stop after current ngừng sau lượt hiện tại, Cancel hủy lượt đã chọn. Remove chỉ gỡ khỏi queue. Cài đặt chung và thông số mỗi dự án được lưu độc lập; nút Chạy theo Cài đặt trong Đọc chữ dùng các bước tùy chọn trong Cài đặt.

Từ 3.0.4, khi không có Inst HQ 3 hợp lệ, app tự dùng Basic cho lượt đó, giữ mức giọng và tổng âm gốc đã chọn. Cài đặt MDX vẫn được lưu cho lần chạy sau. Với các job lỗi thiếu Inst HQ 3, chọn job rồi bấm Resume. Nếu đã sửa transcript sau khi thêm vào Queue, dùng Edit → Save to Queue.

Nếu ghép MP3 bên ngoài, chỉ xác nhận ghép nhanh khi đã căn đúng phim; sai lệch thời lượng tối đa 0,3 giây. Đặt `.timing.json` cạnh MP3 nếu có. Lượt lỗi có thể tự thử lại theo cấu hình (mặc định 3 lần, chờ 20 giây; lỗi cấu hình hoặc dừng chủ động không tự retry).

### Thanh lọc V2 (3.1.4)

Kho mặc định gồm 860 quy tắc nền và 355 mã bổ sung, tổng cộng 1.215. Trong bộ nền có 42 quy tắc được phép tự sửa khi đủ điều kiện. Các quy tắc khác có thể chỉ gợi ý hoặc cảnh báo. Biên tập → Thanh lọc → Xem trước thanh lọc để xem/sửa/gộp/xóa dòng. Với câu trùng đã xác nhận, chọn **Giữ câu sau ở mốc đầu**.

| Chế độ | Hành vi |
| --- | --- |
| An toàn | Chuẩn hóa Unicode, cảnh báo và loại dòng trống thật |
| Cân bằng | Sửa theo cụm, lọc nhiễu và xét gộp cùng vai trong 5 giây khi đủ điều kiện, giữ mốc đầu |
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

## Bảo toàn tính năng

Xem [kế hoạch](docs/RECOVERY_PLAN.md), [danh mục](docs/FEATURE_INVENTORY.md), [kiểm thử](docs/TEST_MATRIX.md) và [lỗi đã biết](docs/REGRESSION_REPORT.md) trước khi sửa mã.
