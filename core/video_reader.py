import os, subprocess, json, tempfile, threading, logging
from pathlib import Path
from fractions import Fraction
import cv2
from config.settings import ROOT, digest


class Cancelled(Exception):
    """Stopped at user request."""


class Job:
    def __init__(self, report=lambda *a: None):
        self.event = threading.Event()
        self.report = report
        self.process = None
        self.retry_limit=0
        self.retry_count=0
        self.retry_now=threading.Event()

    def wait_retry(self,exc,fraction,stage,seconds=20):
        self.check()
        reason=str(exc).lower()
        eligible=isinstance(exc,(MemoryError,TimeoutError,ConnectionError)) or any(t in reason for t in
            ("lp_counters","qwen3 bị ngắt","out of memory","không đủ ram","timed out","connection reset","connection aborted","temporarily unavailable"))
        if not eligible or self.retry_count>=self.retry_limit:return False
        from .feedback14 import reason as describe
        cause=describe(exc)[:140]
        self.retry_count+=1
        self.retry_now.clear()
        for left in range(seconds,0,-1):
            self.check()
            self.report(fraction,f"{stage} • Thử lại sau {left}s • {self.retry_count}/{self.retry_limit} • {cause}")
            if self.retry_now.wait(1):break
        self.check()
        self.report(fraction,stage+" • Đang thử lại")
        return True

    def created(self, path):
        if hasattr(self, "generated_files"):
            try:
                st = path.stat()
                self.generated_files[path] = (
                    st.st_dev,
                    st.st_ino,
                    st.st_size,
                    st.st_mtime_ns,
                )
            except OSError:
                pass

    def check(self):
        if self.event.is_set():
            raise Cancelled

    def cancel(self):
        self.event.set()
        p = self.process
        if p and p.poll() is None:
            try:
                p.kill()
            except OSError:
                pass

    def run(self, args, probe=False, seconds=0, lo=0, hi=1):
        tool = "ffprobe" if probe else "ffmpeg"
        exe = str(ROOT / "bin" / (tool + ".exe")) if os.name == "nt" else tool
        self.check()
        with tempfile.TemporaryFile() as error:
            cmd = (
                [exe, "-v", "error"]
                + (
                    []
                    if probe
                    else ["-nostdin", "-y", "-progress", "pipe:1", "-nostats"]
                )
                + list(map(str, args))
            )
            try:
                p = subprocess.Popen(
                    cmd,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=error,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            except FileNotFoundError:
                raise ValueError("Không tìm thấy " + tool)
            self.process = p
            try:
                self.check()
                if probe:
                    data = p.stdout.read()
                else:
                    data = b""
                    for line in p.stdout:
                        self.check()
                        if seconds and line.startswith(b"out_time_us="):
                            try:
                                f = float(line.split(b"=")[1]) / 1e6 / seconds
                            except ValueError:
                                continue
                            self.report(
                                lo + (hi - lo) * min(1, max(0, f)),
                                getattr(self, "phase", "Xử lý âm thanh và video"),
                            )
                code = p.wait()
                self.check()
                if code:
                    error.seek(0)
                    detail = error.read(1500).decode(errors="replace").strip()
                    logging.error("%s exit %s", tool, code)
                    hint = next((hint for pattern,hint in [
                        ("no space left", "Ổ đĩa đã đầy"),
                        ("permission denied", "Không có quyền truy cập"),
                        ("no such file", "Không tìm thấy tệp"),
                        ("invalid data found", "Dữ liệu đầu vào không hợp lệ"),
                        ("unknown encoder", "Không tìm thấy bộ mã hóa"),
                    ] if pattern in detail.lower()), "Không xử lý được tệp")
                    raise ValueError(f"{hint} • {tool} (mã {code})" + (f" • {detail}" if detail else ""))
                return data
            finally:
                if p.poll() is None:
                    p.kill()
                p.wait()
                p.stdout.close()
                self.process = None


def probe(path, job):
    p = Path(path).resolve()
    if not p.is_file() or p.suffix.lower() not in {
        ".mp4",
        ".mov",
        ".avi",
        ".mkv",
        ".m4v",
        ".webm",
    }:
        raise ValueError("Chọn video MP4, MKV, MOV, AVI, M4V hoặc WebM.")
    obj = json.loads(job.run(["-show_format", "-show_streams", "-of", "json", p], True))
    v = next(
        (
            s
            for s in obj["streams"]
            if s["codec_type"] == "video"
            and not s.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    a = next((s for s in obj["streams"] if s["codec_type"] == "audio"), {})
    if not v:
        raise ValueError("Không tìm thấy hình ảnh video.")
    d = float(v.get("duration") or obj["format"].get("duration", 0))
    if d <= 0:
        raise ValueError("Không đọc được thời lượng.")
    return dict(
        tracks=[
            dict(
                index=s["index"],
                codec=s["codec_name"],
                language=s.get("tags", {}).get("language", "und"),
                title=s.get("tags", {}).get("title", ""),
            )
            for s in obj["streams"]
            if s["codec_type"] == "subtitle"
            and s.get("codec_name")
            in {"mov_text", "subrip", "ass", "ssa", "webvtt", "text"}
        ],
        path=str(p),
        duration=d,
        rotation=next(
            (
                int(x["rotation"])
                for x in v.get("side_data_list", [])
                if "rotation" in x
            ),
            0,
        ),
        width=v["width"],
        height=v["height"],
        fps=float(
            Fraction(
                v["avg_frame_rate"]
                if v["avg_frame_rate"] != "0/0"
                else v["r_frame_rate"]
            )
        ),
        audio=a.get("codec_name", ""),
        codec=v["codec_name"],
        index=v["index"],
        size=p.stat().st_size,
        key=digest([str(p), p.stat().st_size, p.stat().st_mtime_ns]),
    )


class Reader:
    def __init__(self, video):
        self.video = video
        self.cap = cv2.VideoCapture(video["path"])
        if not self.cap.isOpened():
            raise ValueError("OpenCV không đọc được video này.")
        self.pos = -1

    def frame(self, t):
        i = max(0, int(t * self.video["fps"] + 1e-6))
        if i <= self.pos or i - self.pos > max(30, self.video["fps"]):
            self.cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            self.pos = i - 1
        while self.pos < i:
            if not self.cap.grab():
                return None
            self.pos += 1
        ok, img = self.cap.retrieve()
        return img if ok else None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.cap.release()
