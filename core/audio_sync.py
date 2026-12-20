import numpy as np, soundfile as sf
from pathlib import Path
from config.settings import digest, DATA

SR = 24000


def fit(path, span, low, high, job):
    audio, sr = sf.read(str(path), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    factor = len(audio) / sr / span
    high = min(1.35, high)
    if factor > 1.001 and high > 1:
        target = path.parent / (digest([path.name, span, low, high, SR]) + ".fit.wav")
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
        audio, sr = sf.read(str(target), dtype="float32")
    if sr != SR:
        audio = np.interp(
            np.arange(round(len(audio) * SR / sr)) * sr / SR,
            np.arange(len(audio)),
            audio,
        ).astype("float32")
    return audio


def timeline(
    rows, paths, duration, dest, job, low=0.85, high=1.2, offset=0, preview=False
):
    frames = round(duration * SR)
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
            out.seek(start)
            old = out.read(len(audio), dtype="float32")
            out.seek(start)
            out.write(old + audio)
            job.report(0.24 * (i + 1) / len(rows), "Căn lời thoại")
