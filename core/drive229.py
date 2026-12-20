"""Hand off a finished MP4 to a user-confirmed local Google Drive folder."""

from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import os, re, tempfile, json
from config.settings import DATA

WEB = "https://drive.google.com/?authuser=0"
DOWNLOAD = "https://www.google.com/drive/download/"


def web_folder(text):
    s = text.strip()
    if not s or s == WEB:
        return WEB
    u = urlsplit(s)
    if u.scheme != "https" or u.netloc != "drive.google.com":
        raise ValueError("Dán liên kết thư mục từ drive.google.com.")
    folder = (
        u.path.rstrip("/").split("/")[-1]
        if "/folders/" in u.path
        else parse_qs(u.query).get("id", [""])[0]
    )
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", folder):
        raise ValueError("Mở thư mục trên Drive rồi sao chép liên kết.")
    return s


def client():
    for item in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
        path = os.environ.get(item)
        if not path:
            continue
        root = Path(path) / "Google" / "Drive File Stream"
        for p in [
            root / "GoogleDriveFS.exe",
            *sorted(root.glob("[0-9]*/GoogleDriveFS.exe"), reverse=True),
        ]:
            if p.is_file():
                return p
    return None


def roots():
    # Do not guess the account when several virtual drives are mounted.
    paths = []
    if os.name == "nt":
        import ctypes

        mask = ctypes.windll.kernel32.GetLogicalDrives()
        for i in range(26):
            if mask & (1 << i):
                drive = chr(65 + i) + ":/"
                if ctypes.windll.kernel32.GetDriveTypeW(drive) in (3, 6):
                    paths.extend(
                        Path(drive) / name
                        for name in ("My Drive", "Drive của tôi", "Google Drive")
                    )
    paths.extend([Path.home() / "Google Drive", Path.home() / "My Drive"])
    return [p for p in paths if p.is_dir()]


def location(text):
    text = text.strip().strip('"')
    if text.lower().startswith(("https:", "http:")):
        raise ValueError(
            "Dán link web ở ô phía trên. Để tự tải, chọn thư mục Google Drive trong File Explorer."
        )
    if not text or text.startswith(("\\\\", "//")) or not Path(text).is_absolute():
        raise ValueError("Chọn đường dẫn đầy đủ trên máy qua nút Chọn thư mục.")
    p = Path(text)
    if not p.is_dir():
        raise ValueError(
            "Không tìm thấy thư mục. Hãy đăng nhập Google Drive cho máy tính rồi chọn lại."
        )
    p = p.resolve(strict=True)
    if p == p.parent or DATA.resolve() in (p, *p.parents):
        raise ValueError("Hãy chọn thư mục đồng bộ bên trong Google Drive.")
    return p


def signature(p):
    s = p.stat()
    return json.dumps([s.st_dev, s.st_ino])


def verify(text):
    p = location(text)
    try:
        with tempfile.NamedTemporaryFile(prefix=".dub-check-", dir=p) as test:
            test.write(b"OK")
            test.flush()
    except OSError:
        raise ValueError("Thư mục không cho ghi. Kiểm tra quyền và dung lượng.")
    return str(p), signature(p)


def inside(path, folder):
    return Path(path).resolve().is_relative_to(Path(folder).resolve())


def deliver(path, dest, expected, j):
    source = Path(path)
    if (
        not source.is_file()
        or source.suffix.lower() != ".mp4"
        or not source.stat().st_size
    ):
        raise ValueError("Hãy chọn MP4 có dữ liệu.")
    root = location(dest)
    if not expected or signature(root) != expected:
        raise ValueError("Thư mục hoặc ổ Drive đã thay đổi. Kiểm tra và lưu lại.")
    if inside(source, root):
        return "MP4 đã nằm trong thư mục đã chọn. Kiểm tra đồng bộ trong Google Drive."
    size = source.stat().st_size
    before = source.stat().st_mtime_ns
    with tempfile.TemporaryDirectory(prefix=".videodub-", dir=root) as td:
        work = Path(td) / "video.part"
        with source.open("rb") as src, work.open("xb") as f:
            while True:
                j.check()
                chunk = src.read(4 * 1024**2)
                if not chunk:
                    break
                f.write(chunk)
                j.report(
                    min(0.99, f.tell() / size),
                    "Đang chép vào thư mục Drive • " + source.name,
                )
        if work.stat().st_size != size or source.stat().st_mtime_ns != before:
            raise ValueError("MP4 đã thay đổi. Vui lòng thử lại.")
        j.check()
        if signature(root) != expected:
            raise ValueError("Thư mục Drive đã thay đổi.")
        for i in range(1, 10000):
            target = root / (source.name if i == 1 else f"{source.stem} ({i}).mp4")
            try:
                # On Windows rename refuses to replace an existing destination.
                if os.name == "nt":
                    work.rename(target)
                else:
                    os.link(work, target)
                    work.unlink()
                break
            except FileExistsError:
                continue
        else:
            raise ValueError("Quá nhiều file trùng tên.")
    return f"Đã chép {target.name} vào thư mục đã chọn. Kiểm tra trạng thái đồng bộ trong Google Drive."
