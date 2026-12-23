import hashlib
import numpy as np, soundfile as sf
from pathlib import Path
from config.settings import digest, DATA
from . import pool
from .video_reader import Cancelled

SR = 24000


def fitted_file(path, span, low, high, job):
    """Return the file to mix for a line: the voice itself, or its sped-up copy."""
    info = sf.info(str(path))
    factor = info.frames / info.samplerate / span
    high = min(1.35, high)
    if factor > 1.001 and high > 1:
        # A regenerated line keeps its file name, so the key follows the audio itself.
        with path.open("rb") as stream:
            source = hashlib.file_digest(stream, "sha256").hexdigest()
        target = path.parent / (digest([path.name, source, span, low, high, SR]) + ".fit.wav")
        if not target.exists():
            tmp = target.with_suffix(".tmp.wav")
            try:
                job.run(
                    [
                        "-i",
                        path,
                        "-af",
                        f"atempo={min(high, factor * 1.01)}",
                        "-ar",
                        SR,
                        "-ac",
                        1,
                        tmp,
                    ]
                )
                tmp.replace(target)
                if hasattr(job, "created"):
                    job.created(target)
            finally:
                tmp.unlink(missing_ok=True)
        return target
    return path


def fit(path, span, low, high, job):
    audio, sr = sf.read(str(fitted_file(path, span, low, high, job)), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    if sr != SR:
        audio = np.interp(
            np.arange(round(len(audio) * SR / sr)) * sr / SR,
            np.arange(len(audio)),
            audio,
        ).astype("float32")
    return audio


def prepare(rows, paths, duration, low, high, offset, job):
    """Create missing sped-up copies side by side. timeline() then only reads them.

    Any failure is left for the ordered loop, which reports it with its line number.
    Returns the share of the progress bar already used.
    """
    limit = pool.workers()
    if limit < 2:
        return 0
    wanted = {}
    for row, path in zip(rows, paths):
        job.check()
        if row["end"] <= offset or row["start"] >= offset + duration:
            continue
        span = row["end"] - row["start"]
        cap = 1 if row.get("pace") else high
        try:
            info = sf.info(str(path))
            if info.frames / info.samplerate / span > 1.001 and cap > 1:
                wanted[(path, span, cap)] = None
        except Exception:
            continue
    if len(wanted) < 2:
        return 0
    done = []

    def work(child, key):
        try:
            return fitted_file(key[0], key[1], low, key[2], child)
        except Cancelled:
            raise
        except Exception:
            return None

    def finished(key, target):
        done.append(key)
        if target and target != key[0] and hasattr(job, "created"):
            job.created(target)
        job.report(0.2 * len(done) / len(wanted), "Căn lời thoại")

    pool.run(job, wanted, work, limit, finished)
    return 0.2


def timeline(
    rows, paths, duration, dest, job, low=0.85, high=1.2, offset=0, preview=False
):
    frames = round(duration * SR)
    used = prepare(rows, paths, duration, low, high, offset, job)
    with sf.SoundFile(
        str(dest),
        "w+",
        samplerate=SR,
        channels=1,
        subtype="FLOAT",
        format="RF64" if frames * 4 >= 2**32 - 4096 else "WAV",
    ) as out:
        zeros = np.zeros(SR * 10, np.float32)
        for i in range(0, frames, len(zeros)):
            job.check()
            out.write(zeros[: frames - i])
        late = []
        for i, (row, path) in enumerate(zip(rows, paths, strict=True)):
            job.check()
            if row["end"] <= offset or row["start"] >= offset + duration:
                continue
            try:
                audio = fit(
                    path,
                    row["end"] - row["start"],
                    low,
                    1 if row.get("pace") else high,
                    job,
                )
                if row.get("bo_locked"):
                    origin = round(row["start"] * SR)
                    for a, b in sorted(row.get("bo_mute", [])):
                        lo = max(0, round(a * SR) - origin)
                        size = round(b * SR) - origin - lo
                        if lo < len(audio) and size > 0:
                            audio = np.concatenate(
                                (audio[:lo], np.zeros(size, np.float32), audio[lo:])
                            )
            except ValueError as exc:
                raise ValueError(f"Dòng {i + 1} • {exc}") from None
            start = round((row["start"] - offset) * SR)
            if start < 0:
                audio = audio[-start:]
                start = 0
            if start + len(audio) > frames:
                if not preview:
                    raise ValueError(
                        f"Dòng {i + 1} vượt cuối video. Điều chỉnh thời gian hoặc tốc độ."
                    )
                audio = audio[: frames - start]
            if i + 1 < len(rows) and row["end"] <= rows[i + 1]["start"]:
                following = round((rows[i + 1]["start"] - offset) * SR)
                if following < frames and start + len(audio) > following + SR // 10:
                    late.append(i + 1)
            out.seek(start)
            old = out.read(len(audio), dtype="float32")
            out.seek(start)
            out.write(old + audio)
            job.report(used + (0.24 - used) * (i + 1) / len(rows), "Căn lời thoại")
        if late and not preview:
            shown = ", ".join(map(str, late[:10])) + ("…" if len(late) > 10 else "")
            job.timing_notice = f"{len(late)} câu đọc lấn sang câu kế (dòng {shown})"
