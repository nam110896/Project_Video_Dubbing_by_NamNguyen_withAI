# Video Dubber Pro — Vietnamese Subtitle AI Dubber

**Project owner:** Nam Nguyen  
**Version (source):** 3.0.2<br>
**Platform:** Windows 10/11, 64-bit  
**Interface:** Vietnamese and English

A desktop application for reading subtitles from video, editing and translating text,
synthesizing Vietnamese narration, synchronizing speech, and exporting dubbed MP4.

## 1. Features

- [3.0.2](README_3.0.2.md) introduces a versioned offline cleaning dictionary, review candidates and learning from approved transcripts.

- [3.0.1](README_3.0.1.md) adds five explicit queue workflows, including export with a selected narration MP3.

- [3.0.0](README_3.0.0.md) introduces a persistent video and audiobook FIFO queue with isolated background processing, batch imports and per-project settings.
- [2.2.35](README_2.2.35.md) adds multiline foreign OCR, sorting, batch replacement and saved regions.
- [2.2.34](README_2.2.34.md) improves Vietnamese recognition of one to three subtitle lines.

- 2.2.33 adds multi-frame Vietnamese OCR by default, automatic cleanup, editable review windows, TXT project transcripts and advanced voice controls for MP4. See [the 2.2.33 guide](README_2.2.33.md).

- Version 2.2.32 supports confirmed quick export of a pre-timed MP3 when the transcript differs. See [README_2.2.32.md](README_2.2.32.md).

- 2.2.31 adds portable audiobook folders, transcript editing, filter review, automatic recovery and narration checks. Drive delivery has been removed. See [README_2.2.31.md](README_2.2.31.md).

- 2.2.30 adds audiobook filtering, a shared pronunciation dictionary, TXT export with missing pronunciations, English voice checks and pause/resume controls. See README_2.2.30.md.

- 2.2.28 adds English multi-frame OCR, bilingual audiobook processing, and light/dark Vietnamese and English UI. See README_2.2.28.md.

- Local OCR with selectable subtitle region, configurable scan frequency, subtitle cleanup, and SRT/TXT import/export.
- AI Translation Lab for comparing models, and editing and translating subtitles.
- Offline VieNeu-TTS and Piper; optional Edge TTS, Azure, Google TTS and Local API.
- Speech timing, adjustable maximum speed (for example 1.35×), and overlapping speech support.
- Recoverable project state, interruption handling, speech cache and resume.
- Quick and normal MP4 export, audio mixing, video trimming and merger.
- Per-machine Property diagnostics and Auto Optimize.
- Đọc sách: paste/import Vietnamese text, divide into at most 15 whitespace-delimited words per segment, synthesize, resume and export MP3/WAV without opening a video.

## 2. Download & install (Windows 10/11, 64-bit)

### New installation — Full Setup (recommended)

1. Open [GitHub Releases](https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI/releases).
2. Under **Assets**, download the latest published `VietnameseSubtitleAIDubberPro_Full_Setup_<version>.exe`.
3. Run the installer and open Video Dubber Pro from the Start menu.

Full Setup includes the application, Windows runtime, FFmpeg and the bundled
offline OCR and voice models. No previous version, Python or terminal is needed.

**Availability:** Check Releases for a matching installer or obtain Full Setup from the project owner. The Update EXE requires an existing installation.

### Existing installation — optional small update

For an existing supported 2.2.6–3.0.1 installation with bundled SQLite, save your project, close the app,
and run Update 3.0.2 from the project owner (or the release once published).
You may also install Full Setup over an existing installation after closing
the app. Verify the version after installation.

Default installation folder: `%LOCALAPPDATA%\\Programs\\VietnameseSubtitleAIDubberPro`.
See [Windows installation](docs/INSTALL_WINDOWS.md) for details.

### Hardware

Start with Property → Auto Optimize. An 8 GB PC can use Low Memory settings;
16 GB or more is preferable for long films. Available RAM, CPU and disk
space determine actual throughput. VieNeu Nano is CPU-oriented. A GPU
listed in Property does not guarantee that engine uses GPU acceleration.
Reserve disk space for the source, intermediate speech, and final MP4.

## 3. Hướng dẫn sử dụng

### Quy trình thủ công

1. **Video → Mở video.** Chọn file video và khoanh vùng chữ cần đọc.
2. **Đọc chữ.** Chọn OCR, ngôn ngữ, tần suất đọc và thời gian bỏ intro/outro nếu cần. Quét hoặc nhập SRT/TXT có sẵn.
3. **Biên tập.** Sửa câu, vai đọc và mốc thời gian. Dùng **Thanh lọc** để giảm dòng trùng, lỗi OCR và chữ rác. Kiểm tra nội dung và dịch sang tiếng Việt khi cần.
4. **Giọng AI.** Chọn VieNeu-TTS hoặc Piper để đọc offline nếu đã cài mô hình. Thử giọng, chọn tốc độ, mức song song. Bấm Tạo giọng AI.
5. **Trộn âm.** Chỉnh âm gốc, giọng Việt, thoại, nhạc/nền và nghe thử khi dùng chế độ Bình thường.
6. **Xuất.** Chọn thư mục đầu ra, tên phim và chế độ MP4. **Nhanh** cho phép chỉnh âm gốc 0–100% (mặc định 50%), giọng lồng tiếng luôn 100%, giữ hình khi tương thích. **Bình thường** dùng thông số trộn đã cài. Bấm Xuất MP4 và kiểm tra kết quả.

### Auto Process

Trong **Cài đặt**, chọn các bước OCR, dịch, TTS, tạo giọng và xuất MP4.
Chọn chế độ Nhanh hoặc Bình thường; khi chọn Nhanh, chỉnh Âm gốc (ví dụ 30%). Tab Xuất đồng bộ ngay. Bấm Lưu hoặc Đặt làm mặc định, sau đó bắt đầu Auto Process ở tab
Đọc chữ. Khi không bật bước tạo giọng và xuất, quy trình dừng ở Biên tập.

### Lưu và tiếp tục project

- Bấm **Tạm dừng** và chờ lưu xong. Khi dừng hoặc gặp lỗi, chọn lượt đã lưu rồi bấm **Tiếp tục**. Hủy bỏ lượt đang chọn.
- Dự án tự lưu theo video ở %LOCALAPPDATA%\VietDubPro\Studio21\Projects\project-<tên phim>. Mở lại video cũ để chuyển trạng thái cũ sang thư mục mới. Lần sau mở qua **Mở thư mục dự án** hoặc danh sách trong Cài đặt.
- Dự án tự lưu tham chiếu vị trí video nguồn. Để chuyển máy, dùng **Tạo thư mục dự án** tạo project portable, sao chép toàn bộ Media, State, Voices và Output, mở ở máy mới rồi chọn Tiếp tục. Cài cùng mô hình và thiết lập đăng nhập riêng trên từng máy.
- Quick export tự lưu từng đoạn AAC khoảng 5 phút để dùng lại. Khi tiếp tục, app có thể dựng lại bản đọc và ghép lại file cuối. Thay giọng hoặc cấu hình sẽ tạo cache riêng. Mỗi mức âm gốc có checkpoint AAC riêng; chuyển về 50% vẫn dùng lại cache cũ nếu khớp.

### Đọc sách

Nhập TXT hoặc dán văn bản, duyệt thay đổi tại **Lọc văn bản**, chọn **Process Transcript** và chỉnh các dòng. Giọng Việt lấy từ vai A. Dùng **Tạo giọng AI và xuất** để tạo MP3 trong thư mục dự án. Xem [hướng dẫn](README_2.2.31.md).

### Dọn bộ nhớ

Sau khi xác nhận MP4 thành công, có thể dùng Hoàn tất và dọn dẹp.
**Vệ sinh bộ nhớ** có thể xóa sản phẩm và dữ liệu đệm do app quản lý;
sao lưu dữ liệu cần giữ. Chức năng được thiết kế để bảo vệ input. Không
xóa thư mục Projects nếu còn dự án cần tiếp tục.

## 4. Run from source (developer)

Install Git and Python 3.12 64-bit. The source needs the matching
model files and FFmpeg executables from a supported installed app
(prefer 2.2.25 or later). The runtime preparation script only copies bundled resources,
never the user's VietDubPro data folder.

~~~powershell
git clone https://github.com/nam110896/Project_Video_Dubbing_by_NamNguyen_withAI.git
Set-Location Project_Video_Dubbing_by_NamNguyen_withAI
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
powershell.exe -NoProfile -File scripts\prepare_runtime.ps1
.\.venv\Scripts\python.exe main.py
~~~

For a custom installation pass -InstalledApp "D:\Apps\VideoDubber" to
prepare_runtime.ps1. If PowerShell policy blocks scripts, copy the installed
_internal\models and _internal\bin directories manually into the checkout.
Package installation may require internet. Network TTS,
model downloads and external AI providers require their own connection
and credentials. Avoid using two instances against the same project.

Linux can run selected source-level tests with FFmpeg/FFprobe on PATH and
Qt's offscreen platform; Windows is the intended desktop platform.

## 5. Tests and packaging

~~~powershell
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv\Scripts\python.exe -m pytest -q tests/test_quick26.py tests/test_fast22.py tests/test_quick24.py tests/test_projects25.py
~~~

Additional tests cover OCR, TTS, translation, resume, portable projects,
and cleanup. Tests using real models need the corresponding files.
Version 2.2.27 adds a settings-faithful Auto Process and independent audiobook projects. See the release notes for test scope. Native Windows launch and installation still require smoke testing.

Build the small updater with NSIS: `makensis packaging/Update_3.0.2.nsi`.
Build a standalone Full Setup only when explicitly preparing a release;
see [Release workflow](docs/RELEASES.md). The older build scripts are retained
for reference. See [3.0.2 test report](Kiem_thu_3.0.2.md) for verification and limitations.

## 6. Repository layout

| Directory | Purpose |
| --- | --- |
| app/ | PySide6 UI, settings and tasks |
| core/ | OCR, cleanup, translation, timing, FFmpeg and projects |
| tts/, vieneu/, vieneu_utils/ | Speech synthesis |
| config/, assets/ | Application configuration, icon and theme |
| models/ | Model documentation; weights provided by installer |
| tests/ | Regression and integration tests |
| packaging/ | Windows installer scripts |
| releases/ | Previously published small updater and source archive |
| docs/, scripts/ | Installation guides and development utilities |

## 7. Privacy and third-party components

Projects, logs, AI credentials, voice caches and user videos must not be
committed. Use only content you have permission to process and distribute.
Local OCR and local voices can operate offline with their installed models.
Optional online AI and TTS providers send the requested content to their
respective services. The Drive connection feature was removed in 2.2.31. Third-party software and models retain their own
licenses and notices. This README does not declare a new project-wide
open-source license.

For changes by version, see README_3.0.2.md, README_3.0.1.md, README_3.0.0.md, README_2.2.30.md, README_2.2.29.md, README_2.2.28.md, README_2.2.27.md, README_2.2.26.md, README_2.2.25.md and earlier README files.
