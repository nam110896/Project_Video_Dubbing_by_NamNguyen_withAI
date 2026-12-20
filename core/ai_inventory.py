"""Inspect local assets before offering any download. Never launch a discovered file on scan."""

import os, sys, re, shutil, uuid
from pathlib import Path
import requests
from . import ai_storage as storage
from . import builtin_qwen as q
from . import local_review as ai


def installed_ollama():
    if storage.exe:
        return storage.exe
    candidates = []
    if os.name == "nt":
        import winreg

        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(
                    hive,
                    r"Software\Microsoft\Windows\CurrentVersion\Uninstall\Ollama_is1",
                ) as key:
                    candidates.append(
                        Path(winreg.QueryValueEx(key, "InstallLocation")[0])
                    )
            except OSError:
                pass
    for key in ("LOCALAPPDATA", "ProgramFiles"):
        if os.getenv(key):
            p = Path(os.environ[key])
            candidates.extend([p / "Programs" / "Ollama", p / "Ollama"])
    for folder in candidates:
        for name in ("ollama app.exe", "ollama.exe"):
            exe = folder / name
            if exe.is_file():
                return exe
    cli = shutil.which("ollama")
    if cli and Path(cli).is_absolute():
        return Path(cli)
    return None


def tags():
    try:
        with requests.Session() as s:
            s.trust_env = False
            res = s.get(
                f"http://127.0.0.1:{storage.port}/api/tags",
                timeout=(0.6, 2),
                allow_redirects=False,
            )
            if res.status_code == 200:
                return {
                    (m.get("name") or m.get("model")): m.get("digest")
                    for m in res.json()["models"]
                    if not m.get("remote_host") and not m.get("remote_model")
                }
    except (requests.RequestException, ValueError, TypeError, AttributeError, KeyError):
        pass
    return None


def local_models():
    root = storage.models()
    path = root / "manifests" / "registry.ollama.ai" / "library" / "qwen3"
    return {f"qwen3:{tag}" for tag in ["4b", "8b", "latest"] if (path / tag).is_file()}


def discover(folders, job):
    job.check()
    job.report(0, "Đang kiểm tra Qwen3 và Ollama trên máy")
    installed = q.ready() and q.verify(q.MODEL, job)
    if storage.exe:
        try:
            storage.ensure(job)
        except (OSError, ValueError):
            pass
    running = tags()
    known = running if running is not None else local_models()
    exe = installed_ollama()
    setup = None
    gguf = None
    invalid = False
    for directory in dict.fromkeys(folders):
        if not directory:
            continue
        d = Path(directory)
        try:
            if not d.is_dir():
                continue
            for p in d.iterdir():
                job.check()
                if (
                    not setup
                    and re.fullmatch(r"OllamaSetup(?:\s*\(\d+\))?\.exe", p.name, re.I)
                    and p.is_file()
                ):
                    setup = p
                if (
                    not installed
                    and not gguf
                    and p.suffix.lower() == ".gguf"
                    and p != q.MODEL
                    and p.is_file()
                ):
                    if p.stat().st_size == q.SIZE and q.verify(p, job):
                        gguf = p
                    elif p.name.casefold() == q.FILE.casefold():
                        invalid = True
        except OSError:
            continue
    job.check()
    return dict(
        installed=installed,
        gguf=gguf,
        invalid=invalid or (q.MODEL.exists() and not installed),
        setup=setup,
        running=running is not None,
        models=known,
        exe=exe,
    )


def available(info):
    return ([q.NAME] if info["installed"] else []) + [
        m
        for m in ai.MODELS
        if m != q.NAME and m in info["models"] and (info["running"] or info["exe"])
    ]


def choose(info, preferred):
    ready = available(info)
    if preferred in ready:
        return preferred
    if ready:
        return ready[0]
    if info["gguf"]:
        return q.NAME
    if info["exe"] or info["running"] or info["setup"]:
        return "qwen3:4b"
    return q.NAME


def import_model(source, job):
    if q.ready() and q.verify(q.MODEL, job):
        return q.check(job)
    if not q.verify(source, job):
        raise ValueError("Tệp mô hình không khớp Qwen3 4B Q4_K_M.")
    q.MODEL.parent.mkdir(parents=True, exist_ok=True)
    tmp = q.MODEL.with_name(uuid.uuid4().hex + ".tmp")
    try:
        if shutil.disk_usage(q.MODEL.parent).free < q.SIZE + 50000000:
            raise ValueError("Cần trống 2,6 GB để cài Qwen3.")
        with source.open("rb") as src, tmp.open("xb") as dst:
            while block := src.read(4 * 1024 * 1024):
                job.check()
                dst.write(block)
                job.report(min(0.98, dst.tell() / q.SIZE), "Cài Qwen3 từ tệp trên máy")
        if not q.verify(tmp, job):
            raise ValueError("Dữ liệu sao chép không hợp lệ.")
        job.check()
        tmp.replace(q.MODEL)
        return q.check(job)
    finally:
        tmp.unlink(missing_ok=True)
