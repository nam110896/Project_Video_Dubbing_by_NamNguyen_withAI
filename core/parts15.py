"""Reencode long constant-rate video once, mux one uninterrupted audio stream."""

from fractions import Fraction
from pathlib import Path
import json, math, tempfile
from config.settings import digest
from .subtitle_manager import atomic

SECONDS = 120


def segments(v, codec, j, folder, lo, hi):
    root = getattr(j, "checkpoint", None)
    d = v["duration"]
    source = v.get("source_duration", d)
    if not root or source <= SECONDS or "libx264" not in codec or "-vf" not in codec:
        return None
    meta = json.loads(
        j.run(
            [
                "-select_streams",
                str(v["index"]),
                "-show_entries",
                "stream=r_frame_rate,avg_frame_rate,nb_frames",
                "-of",
                "json",
                v["path"],
            ],
            probe=True,
        )
    )["streams"][0]
    if meta.get("avg_frame_rate") != meta.get("r_frame_rate") or meta.get(
        "avg_frame_rate"
    ) in (None, "0/0"):
        return None
    fps = Fraction(meta["avg_frame_rate"])
    if not 1 <= fps <= 120:
        return None
    if (
        meta.get("nb_frames", "").isdigit()
        and abs(int(meta["nb_frames"]) - source * float(fps)) > 1
    ):
        return None
    vf = codec[codec.index("-vf") + 1]
    if "fps=" in vf and f"fps={fps}," not in vf:
        return None
    size = round(SECONDS * fps)
    total = round(source * float(fps))
    parts = math.ceil(total / size)
    if parts <= 1:
        return None
    tag = digest([v["key"], v["index"], codec, d, str(fps), size])
    entries = []
    for i in range(parts):
        j.check()
        first = i * size
        length = min(size, total - first)
        last = i == parts - 1
        if last:
            length += round((d - source) * float(fps))
        target = root / f"{tag}.{i}.mp4"
        info = target.with_suffix(".json")
        start = lo + (hi - lo) * i / parts
        stop = lo + (hi - lo) * (i + 1) / parts
        reused = False
        if target.is_file() and info.is_file():
            try:
                st = target.stat()
                state=json.loads(info.read_text())
                if isinstance(state,dict):
                    from .portable16 import checksum
                    reused=state.get("size")==st.st_size and state.get("sha256")==checksum(target,j)
                else:
                    reused = state == [st.st_size, st.st_mtime_ns]
            except (ValueError, OSError):
                pass
        j.phase = (
            "Dùng lại đoạn hình" if reused else "Mã hóa đoạn hình"
        ) + f" • {i+1}/{parts}"
        j.report(start, j.phase)
        if not reused:
            flags = list(codec)
            k = flags.index("-vf") + 1
            if not last:
                flags[k] = vf.split(",tpad=")[0]
            with tempfile.TemporaryDirectory(dir=root) as td:
                tmp = Path(td) / "part.mp4"
                j.run(
                    [
                        "-ss",
                        f"{first/float(fps):.9f}",
                        "-i",
                        v["path"],
                        "-map",
                        f"0:{v['index']}",
                        "-an",
                        *flags,
                        "-frames:v",
                        length,
                        "-video_track_timescale",
                        fps.numerator,
                        tmp,
                    ],
                    seconds=length / float(fps),
                    lo=start,
                    hi=stop,
                )
                check = json.loads(
                    j.run(
                        ["-show_entries", "stream=nb_frames", "-of", "json", tmp],
                        probe=True,
                    )
                )["streams"][0]
                if int(check.get("nb_frames") or 0) != length:
                    return None
                tmp.replace(target)
                st = target.stat()
                if getattr(j,"project_root",None):
                    from .portable16 import checksum
                    atomic(info,json.dumps(dict(size=st.st_size,sha256=checksum(target,j))))
                else:atomic(info, json.dumps([st.st_size, st.st_mtime_ns]))
        name = target.resolve().as_posix().replace("'", "'\\''")
        entries.append(f"file '{name}'\nduration {length/float(fps):.10f}\n")
    index = folder / "video.ffconcat"
    index.write_text("ffconcat version 1.0\n" + "".join(entries), encoding="utf8")
    return ["-f", "concat", "-safe", "0", "-i", index]
