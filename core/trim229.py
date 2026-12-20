import tempfile
from pathlib import Path
from .video_reader import probe
from .local229 import fresh, remember


def trim(v, start, end, dest, fast, j):
    dest = Path(dest)
    if not 0 <= start < end <= v["duration"] + 0.001:
        raise ValueError("Kiểm tra điểm đầu và cuối.")
    fresh(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    duration = end - start
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".trim-") as td:
        tmp = Path(td) / "cut.mp4"
        codec = (
            ["-c", "copy", "-avoid_negative_ts", "make_zero"]
            if fast
            else [
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "18",
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
            ]
        )
        j.run(
            [
                "-ss",
                start,
                "-i",
                v["path"],
                "-t",
                duration,
                "-map",
                "0:v:0",
                "-map",
                "0:a:0?",
                "-map_chapters",
                "-1",
                *codec,
                "-movflags",
                "+faststart",
                tmp,
            ],
            seconds=duration,
            hi=0.96,
        )
        actual = probe(tmp, j)["duration"]
        if not fast and abs(actual - duration) > max(0.25, 2 / max(v.get("fps", 1), 1)):
            raise ValueError("Độ dài sau cắt không khớp.")
        j.check()
        with dest.open("xb"):
            pass
        try:
            tmp.replace(dest)
        except BaseException:
            dest.unlink(missing_ok=True)
            raise
        remember(dest)
        return dest, actual
