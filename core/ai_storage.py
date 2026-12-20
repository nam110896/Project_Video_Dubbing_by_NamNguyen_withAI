"""Per-user model storage and private Ollama process."""

import atexit, hashlib, os, shutil, socket, subprocess, tempfile, time, zipfile
from pathlib import Path
import requests
from . import builtin_qwen as q

DEFAULT = q.MODEL
ARCHIVE = "ollama-windows-amd64.zip"
URL = "https://github.com/ollama/ollama/releases/download/v0.40.24/" + ARCHIVE
SIZE = 1784363396
SHA = "facd06d85ff7375a14e8f32a0b32295357a8325500090b7768ab3d3b05dbda7d"
exe = None
signature = ""
process = None
port = 11434


def stop():
    global process
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    process = None


atexit.register(stop)


def configure(model, binary, sha):
    global exe, signature, port
    if binary != exe or sha != signature:
        stop()
        port = 0 if binary else 11434
    exe, signature = binary, sha
    q.MODEL = model


def models():
    if exe:
        return exe.parent.parent / "models"
    return Path(os.getenv("OLLAMA_MODELS") or Path.home() / ".ollama" / "models")


def ensure(job):
    global port, process
    if not exe or (process and process.poll() is None):
        return port
    if not exe.is_file() or checksum(exe, job) != signature:
        raise ValueError(
            "Không tìm thấy đúng bản Ollama. Chọn Cài AI để cài lại hoặc trở về mặc định."
        )
    models().mkdir(parents=True, exist_ok=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    job.report(0, "Đang mở Ollama")
    env = dict(
        os.environ,
        OLLAMA_HOST=f"127.0.0.1:{port}",
        OLLAMA_MODELS=str(models()),
        OLLAMA_NO_CLOUD="1",
    )
    process = subprocess.Popen(
        [str(exe), "serve"],
        cwd=exe.parent,
        env=env,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        with requests.Session() as s:
            s.trust_env = False
            for _ in range(100):
                job.check()
                if process.poll() is not None:
                    break
                try:
                    if (
                        s.get(
                            f"http://127.0.0.1:{port}/api/tags",
                            timeout=0.4,
                            allow_redirects=False,
                        ).status_code
                        == 200
                    ):
                        return port
                except requests.RequestException:
                    pass
                time.sleep(0.2)
        raise ValueError("Không khởi động được Ollama. Kiểm tra thư mục đã chọn.")
    except Exception:
        stop()
        raise


def checksum(p, job):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while data := f.read(4194304):
            job.check()
            h.update(data)
    return h.hexdigest()


def space(folder, n):
    if shutil.disk_usage(folder).free < n + 50000000:
        raise ValueError(
            f"Cần thêm chỗ trống trên ổ đã chọn. Bước này cần {(n + 50000000) / 1e9:.2f} GB."
        )


def download(folder, kind, force, job):
    filename, size, sha, url = (
        (ARCHIVE, SIZE, SHA, URL) if kind else (q.FILE, q.SIZE, q.SHA, q.URL)
    )
    dest = folder / filename
    if dest.resolve() == q.MODEL.resolve():
        raise ValueError("Hãy chọn thư mục tải khác với nơi đang chạy Qwen3.")
    transfer(dest, [], size, sha, url, force, job)
    return dest


def transfer(target, sources, size, sha, url, force, job):
    target.parent.mkdir(parents=True, exist_ok=True)
    source = None
    if not force:
        for p in dict.fromkeys([target, *sources]):
            job.check()
            if p.is_file() and p.stat().st_size == size:
                job.report(0, "Kiểm tra " + p.name)
                if checksum(p, job) == sha:
                    if p == target:
                        return
                    source = p
                    break
    if not source and url is None:
        raise ValueError(
            "Chưa tìm thấy gói hợp lệ. Chọn đúng thư mục chứa "
            + target.name
            + " hoặc dùng Tải AI trước. Không có dữ liệu nào được tải."
        )
    space(target.parent, size)
    with tempfile.TemporaryDirectory(dir=target.parent) as stage:
        tmp = Path(stage) / target.name
        h = hashlib.sha256()
        with tmp.open("xb") as out:

            def write(data):
                job.check()
                out.write(data)
                h.update(data)
                if out.tell() > size:
                    raise ValueError("Tệp tải vượt kích thước dự kiến.")
                job.report(
                    out.tell() / size, ("Sao chép " if source else "Tải ") + target.name
                )

            if source:
                with source.open("rb") as src:
                    while data := src.read(4194304):
                        write(data)
            else:
                job.report(0, "Kết nối để tải " + target.name)
                try:
                    with requests.get(url, stream=True, timeout=(15, 60)) as res:
                        res.raise_for_status()
                        for data in res.iter_content(1048576):
                            write(data)
                except requests.RequestException as e:
                    job.check()
                    raise ValueError(
                        "Tải thất bại. Kiểm tra Internet rồi thử lại. Bản cũ vẫn được giữ."
                    ) from e
        job.check()
        if tmp.stat().st_size != size or h.hexdigest() != sha:
            raise ValueError("Tệp sai mã kiểm tra. Đã giữ nguyên bản cũ.")
        if target == q.MODEL:
            q.release()
        tmp.replace(target)


def install(root, kind, force, dirs, job):
    if kind == 0:
        dest = root / "Qwen3" / q.FILE
        files = [q.MODEL, DEFAULT]
        for d in dirs:
            if d:
                files.extend(Path(d).glob("*.gguf"))
        transfer(dest, files, q.SIZE, q.SHA, None, False, job)
        q.release()
        return dest, exe, signature
    folder = root / "Ollama"
    archive = folder / ARCHIVE
    sources = ([exe.parent.parent / ARCHIVE] if exe else []) + [
        Path(d) / ARCHIVE for d in dirs if d
    ]
    transfer(archive, sources, SIZE, SHA, None, False, job)
    with zipfile.ZipFile(archive) as z:
        space(folder, sum(i.file_size for i in z.infolist()))
        stage = Path(tempfile.mkdtemp(prefix="runtime-", dir=folder))
        try:
            total = sum(i.file_size for i in z.infolist())
            n = 0
            for i in z.infolist():
                job.check()
                path = stage / i.filename
                if not path.resolve().is_relative_to(stage.resolve()):
                    raise ValueError("Đường dẫn trong gói cài đặt không hợp lệ.")
                if i.is_dir():
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, path.open("xb") as dst:
                    while data := src.read(4194304):
                        job.check()
                        dst.write(data)
                        n += len(data)
                        job.report(n / total, "Giải nén Ollama")
            binary = stage / "ollama.exe"
            if not binary.is_file():
                raise ValueError("Gói cài không có ollama.exe.")
            token = checksum(binary, job)
            old = (q.MODEL, exe, signature)
            configure(q.MODEL, binary, token)
            try:
                ensure(job)
            except Exception:
                configure(*old)
                raise
            return q.MODEL, binary, token
        except Exception:
            shutil.rmtree(stage, ignore_errors=True)
            raise
