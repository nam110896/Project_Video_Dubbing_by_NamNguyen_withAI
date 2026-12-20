"""Pinned Qwen3 model and bundled CPU inference. Never poll for upgrades."""

from contextlib import contextmanager
import hashlib, json, os, socket, subprocess, time, uuid, shutil
from config.settings import ROOT, DATA
import requests, threading, atexit
from .subtitle_manager import atomic

NAME = "Qwen3 4B tích hợp"
FILE = "Qwen3-4B-Q4_K_M.gguf"
MODEL = DATA / "Qwen3" / FILE
URL = (
    "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/bc640142c66e1fdd12af0bd68f40445458f3869b/"
    + FILE
)
SIZE = 2497280256
SHA = "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
EXE = ROOT / "bin" / "qwen" / "llama-server.exe"
verified = None


def ready():
    return MODEL.is_file() and MODEL.stat().st_size == SIZE


def identity(path):
    st = path.stat()
    return (
        str(path.resolve()),
        st.st_size,
        st.st_mtime_ns,
        st.st_ctime_ns,
        st.st_ino,
        SHA,
    )


def verify(path, job):
    global verified
    job.check()
    stat = path.stat()
    token = identity(path)
    if verified == token:
        return True
    receipt = path.with_suffix(".verified.json")
    if path == MODEL:
        try:
            if json.loads(receipt.read_text("utf8")) == list(token):
                verified = token
                return True
        except (OSError, ValueError):
            pass
    job.report(0, "Đang kiểm tra dữ liệu Qwen3")
    if stat.st_size != SIZE:
        return False
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(4 * 1024 * 1024):
            job.check()
            h.update(block)
    if h.hexdigest() != SHA:
        return False
    if identity(path) != token:
        return False
    verified = token
    if path == MODEL:
        try:
            atomic(receipt, json.dumps(token))
        except OSError:
            pass
    return True


def check(job):
    if not EXE.is_file():
        raise ValueError("Thiếu bộ chạy Qwen3. Cài lại bản cập nhật.")
    if not ready() or not verify(MODEL, job):
        raise ValueError(
            "Trong Biên tập → AI miễn phí, chọn Qwen3 4B tích hợp rồi bấm Tải AI rồi chọn Cài AI."
        )
    return "Qwen3 đã sẵn sàng trên máy. Bạn có thể ngắt Internet."


def install(job):
    global verified
    job.check()
    if ready() and verify(MODEL, job):
        return check(job)
    part = MODEL.with_suffix(".part")
    try:
        MODEL.parent.mkdir(parents=True, exist_ok=True)
        n = part.stat().st_size if part.exists() else 0
        if n > SIZE:
            part.unlink()
            n = 0
        if n < SIZE:
            job.report(n / SIZE, "Đang kết nối để tải Qwen3")
            headers = {"Accept-Encoding": "identity"}
            if n:
                headers["Range"] = f"bytes={n}-"
            with requests.get(
                URL, headers=headers, stream=True, timeout=(15, 90)
            ) as response:
                response.raise_for_status()
                if response.status_code == 200:
                    n = 0
                elif response.status_code != 206 or not response.headers.get(
                    "Content-Range", ""
                ).startswith(f"bytes {n}-"):
                    raise ValueError("Máy chủ chưa hỗ trợ tải tiếp. Vui lòng thử lại.")
                if shutil.disk_usage(MODEL.parent).free < SIZE - n + 50000000:
                    raise ValueError(
                        "Không đủ dung lượng. Hãy để trống ít nhất 2,6 GB."
                    )
                with part.open("ab" if n else "wb") as f:
                    for block in response.iter_content(512 * 1024):
                        job.check()
                        if n + len(block) > SIZE:
                            raise ValueError("Dung lượng dữ liệu Qwen không đúng.")
                        f.write(block)
                        n += len(block)
                        job.report(n / SIZE, f"Tải Qwen3 • {n / 1e9:.2f} / 2,50 GB")
        if n < SIZE:
            raise ValueError("Chưa tải xong. Bấm Tải AI rồi chọn Cài AI để tiếp tục.")
        if not verify(part, job):
            part.unlink(missing_ok=True)
            raise ValueError("Dữ liệu tải về bị lỗi. Hãy tải lại Qwen3.")
        job.check()
        part.replace(MODEL)
        verified = identity(MODEL)
        try:
            atomic(MODEL.with_suffix(".verified.json"), json.dumps(verified))
        except OSError:
            pass
        return check(job)
    except requests.RequestException:
        raise ValueError(
            "Tải Qwen3 bị gián đoạn. Kiểm tra Internet rồi bấm cài lại để tiếp tục."
        ) from None
    except OSError:
        raise ValueError(
            "Không lưu được Qwen3. Kiểm tra quyền ghi và dung lượng đĩa."
        ) from None


IDLE = 600
_lock = threading.RLock()
_server = None
_timer = None


def release():
    global _server, _timer
    with _lock:
        if _timer:
            _timer.cancel()
            _timer = None
        if _server:
            proc, s, _, _ = _server
            _server = None
            s.close()
            if proc.poll() is None:
                proc.kill()
            proc.wait()


def expire():
    with _lock:
        if _timer is threading.current_thread():
            release()


atexit.register(release)


def start(job):
    job.report(0, "Đang nạp Qwen3 trên máy")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    token = uuid.uuid4().hex
    base = f"http://127.0.0.1:{port}"
    args = [
        str(EXE),
        "-m",
        str(MODEL),
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "--api-key",
        token,
        "--offline",
        "--no-repack",
        "--no-webui",
        "--no-slots",
        "--no-context-shift",
        "-c",
        "8192",
        "-np",
        "1",
        "-ngl",
        "0",
        "-t",
        str(max(1, min(8, (os.cpu_count() or 4) // 2))),
        "--chat-template-kwargs",
        '{"enable_thinking":false}',
    ]
    try:
        proc = subprocess.Popen(
            args,
            cwd=EXE.parent,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except OSError as exc:
        raise ValueError(
            "Không khởi động được bộ chạy Qwen. Hãy kiểm tra bản cài đặt."
        ) from exc
    job.process = proc
    s = requests.Session()
    s.trust_env = False
    s.headers.update({"Authorization": "Bearer " + token})
    try:
        end = time.monotonic() + 180
        while True:
            job.check()
            if proc.poll() is not None or time.monotonic() > end:
                raise ValueError(
                    "Không nạp được Qwen3. Đóng bớt ứng dụng để giải phóng RAM rồi thử lại."
                )
            try:
                if (
                    s.get(
                        base + "/health", timeout=1, allow_redirects=False
                    ).status_code
                    == 200
                ):
                    return proc, s, base, identity(MODEL)
            except requests.RequestException:
                pass
            time.sleep(0.25)
    except BaseException:
        s.close()
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        raise
    finally:
        job.process = None


@contextmanager
def engine(model, job):
    global _timer, _server
    if model != NAME:
        yield
        return
    with _lock:
        check(job)
        if _timer:
            _timer.cancel()
            _timer = None
        if _server and (_server[0].poll() is not None or _server[3] != identity(MODEL)):
            release()
        if not _server:
            _server = start(job)
        proc, s, base, _ = _server
        job.process = proc
        job.qwen = (s, base)
        try:
            job.check()
            yield
        except BaseException:
            release()
            raise
        finally:
            job.process = None
            job.qwen = None
            if _server:
                _timer = threading.Timer(IDLE, expire)
                _timer.daemon = True
                _timer.start()


def infer(messages, schema, job):
    session, base = job.qwen
    job.check()
    try:
        res = session.post(
            base + "/v1/chat/completions",
            json=dict(
                messages=messages,
                temperature=0,
                max_tokens=2600,
                response_format={
                    "type": "json_schema",
                    "json_schema": {"name": "subtitles", "schema": schema},
                },
                chat_template_kwargs={"enable_thinking": False},
            ),
            timeout=(3, 900),
            allow_redirects=False,
        )
        job.check()
        if res.status_code == 400:
            return None
        res.raise_for_status()
        text = res.json()["choices"][0]["message"]["content"]
        result = json.loads(text)
        if (
            isinstance(result, dict)
            and result.keys() == schema["properties"].keys()
            and all(isinstance(t, str) for t in result.values())
        ):
            return result
    except requests.RequestException:
        job.check()
        raise ValueError(
            "Qwen3 bị ngắt trong khi xử lý. Kiểm tra RAM rồi thử lại."
        ) from None
    except (KeyError, TypeError, ValueError, IndexError):
        return None
