"""Frame-aligned AAC checkpoints for the adjustable quick MP4 mix."""
from pathlib import Path
import hashlib
import math
import tempfile

import soundfile as sf
from config.settings import DATA, digest, free
from .local229 import remember
from .portable16 import checksum, STATE
from .subtitle_manager import atomic

SECONDS = 300
FRAME = 1024
DEFAULT_ORIGINAL_PCT = 50


def original_percent(opt):
    """Read older jobs as 50%; keep the volume in a safe integer range."""
    try:
        value = int(opt.get("quick_original_pct", DEFAULT_ORIGINAL_PCT))
    except (ValueError, TypeError, OverflowError):
        return DEFAULT_ORIGINAL_PCT
    return max(0, min(100, value))


def packets(data, skip, count):
    # Native AAC-LC adds one priming frame. Never concatenate encoder padding.
    pos = 0
    for i in range(skip + count):
        if i == skip:
            first = pos
        h = data[pos:pos+7]
        if len(h) != 7 or h[0] != 255 or h[1] & 0xf6 != 0xf0 or h[6] & 3:
            raise ValueError("Đoạn AAC bị thiếu hoặc sai định dạng.")
        size = ((h[3] & 3) << 11) | (h[4] << 3) | (h[5] >> 5)
        if size < 7 or pos + size > len(data):
            raise ValueError("Khung AAC không đầy đủ.")
        pos += size
    return data[first:pos]


def window_key(voice, start, length, rate, job):
    # Hash only the generated PCM used here, including decoder/filter context.
    h = hashlib.sha256()
    with sf.SoundFile(str(voice)) as f:
        left = int(start * f.samplerate / rate)
        right = math.ceil((start + length) * f.samplerate / rate) + 512
        f.seek(min(left, len(f)))
        while f.tell() < min(len(f), right):
            job.check()
            h.update(f.buffer_read(min(131072, right-f.tell()), dtype="float32"))
    return h.hexdigest()


def encode(video, voice, rate, start, frames, pre, tmp, job, lo, hi, original_pct=50):
    length = (frames + pre + 4) * FRAME
    args = ["-filter_complex_threads", "1"]
    filters = []
    include_original = bool(video["audio"] and original_pct)
    sources = [voice] + ([video["path"]] if include_original else [])
    for i, source in enumerate(sources):
        args += ["-ss", f"{start/rate:.9f}", "-t", f"{length/rate:.9f}", "-i", source]
        filters.append(f"[{i}:a:0]aresample={rate}:first_pts=0,aformat=channel_layouts=stereo,"
                       f"volume={original_pct / 100 if i else 1},apad=whole_len={length},"
                       f"atrim=end_sample={length}[s{i}]")
    mix = "[s0][s1]amix=inputs=2:duration=first:normalize=0," if include_original else "[s0]"
    filters.append(mix + "alimiter=limit=0.96:level=0:latency=1[out]")
    job.run([*args, "-filter_complex", ";".join(filters), "-map", "[out]",
             "-c:a", "aac", "-profile:a", "aac_low", "-aac_coder", "fast", "-b:a",
             "128k" if rate == 24000 else "192k", "-f", "adts", tmp],
            seconds=length/rate, lo=lo, hi=hi)
    return packets(tmp.read_bytes(), 1 + pre, frames)


def cached_mix(video, voice, opt, work, job):
    project = getattr(job, "project_root", None)
    base = Path(project) / STATE if project else DATA
    cache = base / "Mix24"
    if cache.resolve().parent != base.resolve() or (project and base.resolve().parent != Path(project).resolve()):
        raise ValueError("Thư mục lưu âm thanh nằm ngoài dự án.")
    cache.mkdir(parents=True, exist_ok=True)
    rate = 24000 if opt.get("fast_export") else 44100
    total = math.ceil(video["duration"] * rate / FRAME)
    step = max(1, math.ceil(SECONDS * rate / FRAME))
    n = math.ceil(total / step)
    initial = .30 if not opt.get("track") else .01
    job.report(initial, "Kiểm tra nội dung phim và bản đọc")
    original_pct = original_percent(opt)
    source = checksum(Path(video["path"]), job) if video["audio"] and original_pct else "silent"
    track = checksum(Path(voice), job) if opt.get("track") else None
    joined = work / "mixed.aac"
    job.mix_hits = 0
    with joined.open("wb") as out:
        for i, frame in enumerate(range(0, total, step), 1):
            job.check()
            count = min(step, total-frame)
            pre = min(frame, math.ceil(rate / FRAME))
            start = (frame-pre)*FRAME
            length = (pre+count+4)*FRAME
            audio = track or window_key(voice, start, length, rate, job)
            # Preserve old 50% checkpoints; other levels must never reuse a
            # checkpoint mixed at a different volume.
            identity = ["mix24-v1", source, audio, rate, frame, count, pre]
            if original_pct != DEFAULT_ORIGINAL_PCT:
                identity.append(original_pct)
            key = digest(identity)
            dest = cache / (key + ".aac")
            stamp = dest.with_suffix(".sha256")
            lo = initial + (.84-initial)*frame/total
            hi = initial + (.84-initial)*(frame+count)/total
            data = None
            try:
                if (not dest.is_symlink() and not stamp.is_symlink()
                        and dest.stat().st_size <= count*1600 and stamp.stat().st_size == 64):
                    block = dest.read_bytes()
                    if hashlib.sha256(block).hexdigest() == stamp.read_text("ascii"):
                        data = packets(block, 0, count)
            except (OSError, ValueError):
                pass
            if data is None:
                job.phase = f"Trộn AAC • Đoạn {i}/{n} • Dùng lại {job.mix_hits}"
                job.report(lo, job.phase)
                free(cache, count*FRAME/rate*64000 + 1048576)
                with tempfile.TemporaryDirectory(dir=cache) as td:
                    tmp = Path(td)/"audio.aac"
                    data = encode(video, voice, rate, start, count, pre, tmp, job, lo, hi, original_pct)
                    tmp.write_bytes(data)
                    tmp.replace(dest)
                    atomic(stamp, hashlib.sha256(data).hexdigest())
                remember(dest, stamp)
                label = "Đã lưu"
            else:
                job.mix_hits += 1
                label = "Dùng lại"
            out.write(data)
            job.report(hi, f"{label} AAC • Đoạn {i}/{n}")
            job.check()
    return ["-f", "aac", "-i", joined], None, None
