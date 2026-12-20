"""Offline, read-only system diagnostics. Never collect paths, accounts or project text."""
import ctypes
import csv
import importlib.metadata
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

VERSION = "2.2.30"
GB = 1024 ** 3


def command(args, timeout=8):
    try:
        result = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if result.returncode == 0:
            return result.stdout.decode("utf-8", errors="replace").strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return ""


def windows_inventory():
    # No scripts downloaded, no shell interpolation, no administrator access.
    exe = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = """[Console]::OutputEncoding=[System.Text.Encoding]::UTF8;
    $ErrorActionPreference='Stop';
    $cpu=@(Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed);
    $gpu=@(Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion);
    @{cpu=$cpu;gpu=$gpu} | ConvertTo-Json -Compress -Depth 4"""
    raw = command([str(exe), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script], 12)
    try:
        d = json.loads(raw)
        return ([{"name": str(c.get("Name") or "").strip(), "physical_cores": c.get("NumberOfCores"),
                  "logical_cores": c.get("NumberOfLogicalProcessors"), "max_mhz": c.get("MaxClockSpeed")}
                 for c in d.get("cpu", [])],
                [{"name": str(g.get("Name") or "").strip(), "driver": g.get("DriverVersion")}
                 for g in d.get("gpu", [])])
    except (ValueError, TypeError, AttributeError):
        return [], []


def nvidia():
    exe = shutil.which("nvidia-smi")
    if not exe and os.name == "nt":
        for folder in (Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32",
                       Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "NVIDIA Corporation/NVSMI"):
            candidate = folder / "nvidia-smi.exe"
            if candidate.is_file():
                exe = str(candidate)
                break
    if not exe:
        return []
    fields = "name,driver_version,memory.total,memory.used,utilization.gpu,temperature.gpu"
    raw = command([exe, "--query-gpu=" + fields, "--format=csv,noheader,nounits"], 4)
    def numeric(x):
        try:
            return float(x.strip())
        except ValueError:
            return None
    return [dict(name=r[0].strip(), driver=r[1].strip(), vram_total_mib=numeric(r[2]),
                 vram_used_mib=numeric(r[3]), utilization_pct=numeric(r[4]), temperature_c=numeric(r[5]))
            for r in csv.reader(io.StringIO(raw)) if len(r) == 6]


def inventory():
    from config.settings import ROOT, MODELS, VOICE
    cpu, gpu = windows_inventory() if os.name == "nt" else ([], [])
    if not cpu:
        name = platform.processor()
        if sys.platform == "linux":
            try:
                name = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
                            if line.startswith("model name"))
            except (OSError, StopIteration):
                pass
        cpu = [{"name": name or "Không xác định", "logical_cores": os.cpu_count()}]
    versions = {}
    for label, module, package in (("Python", None, None), ("ONNX Runtime", "onnxruntime", "onnxruntime"),
                                   ("PyTorch", "torch", "torch"), ("PySide6", "PySide6", "PySide6"),
                                   ("CTranslate2", "ctranslate2", "ctranslate2"), ("NumPy", "numpy", "numpy")):
        if module is None:
            versions[label] = platform.python_version()
            continue
        value = getattr(sys.modules.get(module), "__version__", None)
        if not value:
            try:
                value = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                pass
        versions[label] = str(value) if value else None
    providers = None
    try:
        import onnxruntime as ort
        ort.disable_telemetry_events()
        providers = ort.get_available_providers()
        versions["ONNX Runtime"] = ort.__version__
    except Exception:
        pass
    ffmpeg = str(ROOT / "bin/ffmpeg.exe") if os.name == "nt" else "ffmpeg"
    version = command([ffmpeg, "-version"], 4).splitlines()
    # Only version token, no build-path/configuration output.
    ffver = version[0].split()[2] if version and len(version[0].split()) > 2 else None
    encoders = command([ffmpeg, "-hide_banner", "-encoders"], 4)
    supported = [name for name in ("h264_nvenc", "hevc_nvenc", "h264_qsv", "hevc_qsv", "h264_amf", "hevc_amf", "libx264")
                 if any(len(line.split()) > 1 and line.split()[1] == name for line in encoders.splitlines())]
    nano = MODELS / "nano"
    files = ("config.json", "constants.npz", "text_encoder.onnx", "duration_predictor.onnx", "vector_estimator.onnx", "codec_decoder.onnx")
    return dict(os=platform.system(), os_release=platform.release(), os_version=platform.version(),
                architecture=platform.machine(), cpu=cpu, gpu=gpu, logical_cores=os.cpu_count(),
                runtime_versions=versions, onnx_providers=providers, ffmpeg_version=ffver,
                ffmpeg_listed_encoders=supported, local_models={"VieNeu-TTS": all((nano/f).is_file() for f in files),
                    "Piper": all((MODELS/f).is_file() for f in (VOICE+".onnx", VOICE+".onnx.json"))})


# Keep the Windows ABI and pointer identities stable for all sampling threads.
from functools import lru_cache


class Memory(ctypes.Structure):
    _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [
        (n, ctypes.c_uint64) for n in ("total", "available", "page_total", "page_available",
                                      "virtual_total", "virtual_available", "extended")]


class Counters(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32)] + [
        (n, ctypes.c_size_t) for n in ("peak_working", "working", "quota_peak_paged",
                                      "quota_paged", "quota_peak_nonpaged", "quota_nonpaged",
                                      "pagefile", "peak_pagefile")]


@lru_cache(maxsize=1)
def _system_reader():
    read = ctypes.WinDLL("kernel32.dll")["GlobalMemoryStatusEx"]
    read.argtypes = [ctypes.POINTER(Memory)]
    read.restype = ctypes.c_int
    return read


@lru_cache(maxsize=1)
def _process_reader():
    # Use private functions, never change ctypes.windll's shared argtypes.
    handle = ctypes.WinDLL("kernel32.dll")["GetCurrentProcess"]
    handle.argtypes = []
    handle.restype = ctypes.c_void_p
    read = ctypes.WinDLL("psapi.dll")["GetProcessMemoryInfo"]
    read.argtypes = [ctypes.c_void_p, ctypes.POINTER(Counters), ctypes.c_uint32]
    read.restype = ctypes.c_int
    return handle, read


def _windows_ram():
    total = available = rss = None
    memory = Memory()
    memory.length = ctypes.sizeof(memory)
    try:
        if _system_reader()(ctypes.byref(memory)):
            total, available = memory.total, memory.available
    except (OSError, AttributeError, ctypes.ArgumentError, TypeError):
        pass
    try:
        handle, read = _process_reader()
        c = Counters()
        c.cb = ctypes.sizeof(c)
        if read(handle(), ctypes.byref(c), c.cb):
            rss = c.working
    except (OSError, AttributeError, ctypes.ArgumentError, TypeError):
        pass
    return total, available, rss


def ram_process():
    """Physical memory (bytes) and this process's working set/RSS only."""
    if os.name == "nt":
        return _windows_ram()
    if sys.platform == "linux":
        def fields(path):
            return {line.split(":")[0]: line.split(":")[1].strip() for line in Path(path).read_text().splitlines() if ":" in line}
        mem, proc = fields("/proc/meminfo"), fields("/proc/self/status")
        return tuple(int(d[k].split()[0])*1024 for d,k in ((mem,"MemTotal"),(mem,"MemAvailable"),(proc,"VmRSS")))
    return None, None, None


def cpu_times():
    if os.name == "nt":
        from ctypes import wintypes as w
        idle, kernel, user = w.FILETIME(), w.FILETIME(), w.FILETIME()
        if ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            def n(t): return (t.dwHighDateTime << 32) + t.dwLowDateTime
            return n(kernel)+n(user), n(idle)
    elif sys.platform == "linux":
        v = list(map(int, Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
        return sum(v), v[3]+v[4]
    return None


class Monitor:
    def __init__(self):
        self.previous = None

    def sample(self, disks, gpu=True):
        now, process = time.monotonic(), time.process_time()
        try:
            cpu = cpu_times()
        except (OSError, ValueError, AttributeError):
            cpu = None
        system_pct = app_pct = None
        if self.previous:
            prev, proc0, cpu0 = self.previous
            if now > prev:
                app_pct = round(min(100, max(0, (process-proc0)/(now-prev)/(os.cpu_count() or 1)*100)), 1)
            if cpu and cpu0 and cpu[0] > cpu0[0]:
                system_pct = round(min(100, max(0, (1-(cpu[1]-cpu0[1])/(cpu[0]-cpu0[0]))*100)), 1)
        self.previous = now, process, cpu
        try:
            total, available, rss = ram_process()
        except (OSError, ValueError, KeyError, AttributeError):
            total = available = rss = None
        volumes = {}
        for key, path in disks.items():
            try:
                du = shutil.disk_usage(path)
                volumes[key] = dict(total_bytes=du.total, free_bytes=du.free)
            except (OSError, ValueError):
                volumes[key] = None
        return dict(system_cpu_pct=system_pct, app_cpu_pct=app_pct, ram_total_bytes=total,
                    ram_available_bytes=available, app_ram_bytes=rss,
                    disks=volumes, nvidia=nvidia() if gpu else None)


def recommendation(detail, live, settings):
    out = []
    if settings["backend"] == "VieNeu-TTS":
        out.append("VieNeu Nano: CPUExecutionProvider cố định; có GPU không đồng nghĩa bộ đọc này đang dùng GPU.")
        if settings["nano_steps"] == 16:
            out.append("Có thể thử chế độ 8 bước và nghe lại chất lượng; tốc độ tổng thể cần đo thực tế.")
    if settings["backend"] == "Piper":
        out.append("Piper yêu cầu CUDA nếu provider có mặt; chưa xác nhận phiên suy luận thực tế.")
    if settings["backend"] == "Local API":
        out.append("Local API chạy ngoài app; backend, GPU và RAM của máy chủ không xác định từ phiên này.")
    if settings["backend"] in ("Azure", "Google", "Edge TTS"):
        out.append("Bộ đọc đang chọn là dịch vụ Internet; đổi sang VieNeu/Piper để kiểm tra giọng local.")
    if detail and any("CUDA" in p or "Dml" in p for p in detail.get("onnx_providers") or []):
        out.append("Runtime liệt kê provider tăng tốc; cần thử mô hình để xác minh tương thích.")
    elif live.get("nvidia"):
        out.append("Tìm thấy NVIDIA nhưng runtime chưa báo provider GPU phù hợp. Cần kiểm tra CUDA/runtime trước khi nâng cấp.")
    if live.get("ram_available_bytes") is not None and live["ram_available_bytes"] < 2*GB:
        out.append("RAM còn dưới 2 GiB. Nên giảm số luồng hoặc đóng ứng dụng khác.")
    if not out:
        out.append("Chưa đủ dữ liệu để đề xuất thay đổi.")
    return out


def benchmark(settings, job):
    """Three fixed phrases, single local engine; never touch project caches."""
    import tempfile
    import soundfile as sf
    from tts.multi import Nano, voices
    from tts.local_tts import Local
    from config.settings import MODELS
    kind = settings["backend"]
    if kind not in ("VieNeu-TTS", "Piper"):
        raise ValueError("Benchmark chỉ hỗ trợ VieNeu và Piper chạy local.")
    if kind == "VieNeu-TTS" and not (MODELS/"nano"/"config.json").is_file():
        raise ValueError("Chưa có mô hình VieNeu Nano. Cài AI local trước khi thử.")
    samples = ("Xin chào, hôm nay chúng ta sẽ kiểm tra tốc độ tạo giọng tiếng Việt.",
               "Sau khi hoàn thành công việc, hãy lưu lại kết quả để có thể tiếp tục vào ngày mai.",
               "Đây là một câu hội thoại mẫu dùng để đo thời gian xử lý âm thanh.")
    job.check()
    job.report(0, "Benchmark local • đang nạp mô hình")
    start = time.monotonic()
    from .performance18 import current
    threads=current()["threads"]
    engine = Nano(threads=threads) if kind == "VieNeu-TTS" else Local()
    load = time.monotonic()-start
    session = engine.tts.engine.s_text if kind == "VieNeu-TTS" else getattr(engine.voice,"session",None)
    actual_providers = session.get_providers() if session is not None else None
    audio = synthesis = 0
    with tempfile.TemporaryDirectory() as tmp:
        for i, line in enumerate(samples, 1):
            job.check()
            out = Path(tmp)/"test.wav"
            start = time.monotonic()
            engine.speak(line, settings, out)
            synthesis += time.monotonic()-start
            audio += sf.info(str(out)).duration
            job.report(i/len(samples), f"Benchmark local • {i}/{len(samples)} câu")
        job.check()
    return dict(backend=kind, voice=settings["voice"] if settings["voice"] in voices(kind) else None,
                session_providers=actual_providers, nano_threads=threads if kind=="VieNeu-TTS" else None, nano_steps=settings["nano_steps"] if kind=="VieNeu-TTS" else None,
                speech_rate=settings["rate"], workers=1, sentences=len(samples), model_load_seconds=round(load,3),
                synthesis_seconds=round(synthesis,3), audio_seconds=round(audio,3),
                realtime_factor=round(synthesis/audio,4) if audio else None,
                audio_seconds_per_second=round(audio/synthesis,2) if synthesis else None)
