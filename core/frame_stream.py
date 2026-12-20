"""One sequential FFmpeg decoder. Only the selected rectangle crosses the pipe."""

import math
import os, subprocess as sp, tempfile, logging
from contextlib import contextmanager
import numpy as np
from config.settings import ROOT

FFMPEG = str(ROOT / "bin" / "ffmpeg.exe") if os.name == "nt" else "ffmpeg"


def still(v, sec):
    t = max(0, min(sec, v["duration"] - max(0.08, 1 / v["fps"])))
    return [
        "-v",
        "error",
        "-nostdin",
        "-ss",
        str(t),
        "-i",
        v["path"],
        "-map",
        "0:" + str(v["index"]),
        "-frames:v",
        "1",
        "-vf",
        "scale='min(1280,iw)':-2",
        "-c:v",
        "png",
        "-threads",
        "1",
        "-f",
        "image2pipe",
        "pipe:1",
    ]


@contextmanager
def stream(v, roi, hz, start, job, limit=None, stop=None):
    l, t, r, b = roi
    if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
        raise ValueError("Chọn lại vùng chữ trong khung video.")
    w, h = v["width"], v["height"]
    if v.get("rotation", 0) % 180:
        w, h = h, w
    x, y = math.ceil(l * w - 1e-8), math.ceil(t * h - 1e-8)
    width, height = math.floor(r * w + 1e-8) - x, math.floor(b * h + 1e-8) - y
    if min(width, height) < 6:
        raise ValueError("Vùng phụ đề quá nhỏ.")
    from .watermark import intersections

    masks = list(intersections(v, x, y, width, height))
    rate = f"{hz:.8f}"
    filt = f"fps=fps={rate}:start_time=0:round=up:eof_action=pass,crop={width}:{height}:{x}:{y}:exact=1"
    cmd = [FFMPEG, "-nostdin", "-v", "error"]
    if start:
        cmd += ["-ss", f"{start:.6f}"]
    if stop is not None:
        if stop <= start:
            raise ValueError("Khoảng quét trống.")
        cmd += ["-t", f"{stop - start:.6f}"]
    cmd += ["-i", v["path"], "-map", f"0:{v['index']}", "-an", "-sn", "-vf", filt]
    if limit:
        cmd += ["-frames:v", str(limit)]
    cmd += ["-pix_fmt", "bgr24", "-threads", "1", "-f", "rawvideo", "pipe:1"]
    job.check()
    with tempfile.TemporaryFile() as err:
        p = sp.Popen(
            cmd,
            stdout=sp.PIPE,
            stdin=sp.DEVNULL,
            stderr=err,
            creationflags=getattr(sp, "CREATE_NO_WINDOW", 0),
        )
        job.process = p

        def frames():
            while True:
                job.check()
                data = p.stdout.read(width * height * 3)
                job.check()
                if not data:
                    if p.wait():
                        err.seek(0)
                        logging.error(
                            "FFmpeg OCR %s", err.read(500).decode(errors="replace")
                        )
                        raise ValueError(
                            "FFmpeg không đọc được hình ảnh. Kiểm tra video và vùng chữ."
                        )
                    return
                if len(data) != width * height * 3:
                    raise ValueError("Khung hình không đầy đủ.")
                image = np.frombuffer(data, dtype=np.uint8).reshape(height, width, 3)
                if masks:
                    image = image.copy()
                    for target in masks:
                        image[target] = 0
                yield image

        try:
            yield frames()
        finally:
            if p.poll() is None:
                p.kill()
            p.stdout.close()
            p.wait()
            job.process = None
