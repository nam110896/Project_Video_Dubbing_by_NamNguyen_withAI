"""Sample across the timeline and select a subtitle band, keeping manual overrides."""

import re, tempfile
from pathlib import Path
import cv2
import numpy as np
from .frame_stream import stream
from .subtitle_manager import read_srt, validate

AUTO = "Việt tự động"
PRESETS = {
    "Trên": (0, 0, 1, 0.33),
    "Giữa": (0, 0.29, 1, 0.71),
    "Dưới": (0, 0.67, 1, 1),
}


def extract(video, index, job):
    if index not in [t["index"] for t in video.get("tracks", [])]:
        raise ValueError("Không tìm thấy phụ đề văn bản đã chọn.")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "sub.srt"
        job.run(
            ["-i", video["path"], "-map", f"0:{index}", "-c:s", "srt", path],
            seconds=video["duration"],
        )
        rows = []
        for r in read_srt(path):
            t = re.sub(
                r"(?i)</?(?:i|b|u|font)(?:\s+[^>]*)?>|\{\\[^}]*\}", "", r["text"]
            ).strip()
            end = min(r["end"], video["duration"])
            if t and r["start"] < end:
                rows.append(dict(r, text=t, original=t, end=end))
        if not rows:
            raise ValueError(
                "Không có lời thoại trong phụ đề này. Hãy thử quét chữ trên hình."
            )
        validate(rows, video["duration"])
        return rows


def band(frames):
    # Prefer recurring rows with changing content to logos in the corners.
    hits = []
    for i, (time, img, boxes) in enumerate(frames):
        h, w = img.shape[:2]
        for x, y, r, b in boxes:
            width = (r - x) / w
            if width < 0.10 or b - y < 6 or r - x < 1.5 * (b - y):
                continue
            center = (x + r) / 2 / w
            weight = width * (1 - 0.65 * abs(center - 0.5))
            signature = cv2.resize(
                cv2.cvtColor(img[y:b, x:r], cv2.COLOR_BGR2GRAY), (60, 10)
            )
            hits.append((i, y / h, b / h, weight, signature))
    if not hits:
        return None

    def score(hit):
        i, y, b, weight, sig = hit
        repeats = sum(
            1
            for j, u, v, _, s in hits
            if j != i
            and abs(y - u) < 0.025
            and abs(b - v) < 0.025
            and cv2.absdiff(s, sig).mean() < 7
        )
        return weight * (0.18 if repeats >= max(3, len(frames) * 0.38) else 1)

    groups = []
    for hit in sorted(hits, key=lambda t: t[1] + t[2]):
        mid = (hit[1] + hit[2]) / 2
        if groups and mid - groups[-1][0] < 0.115:
            groups[-1][1].append(hit)
        else:
            groups.append((mid, [hit]))
    ranked = sorted(
        [(sum(map(score, g)), g) for _, g in groups], key=lambda t: t[0], reverse=True
    )
    best, selected = ranked[0]
    selected = list(selected)
    for value, group in ranked[1:]:
        if value >= best * 0.38 and len({a[0] for a in group}) >= 2:
            selected += group
    top = min(o[1] for o in selected)
    bot = max(o[2] for o in selected)
    margin = max(
        0.06, min(0.15, float(np.median([o[2] - o[1] for o in selected])) * 1.25)
    )
    roi = (0.0, max(0.0, top - margin), 1.0, min(1.0, bot + margin))
    return roi, sorted(set(o[0] for o in selected))


def analyze(video, job, selection=(0, 0, 1, 1), span=None):
    from .ocr_engine import OCR

    reader = OCR(AUTO)
    begin, stop = span or (0, video["duration"])
    dur = stop - begin
    samples = []
    starts = (
        [0.0]
        if dur < 10
        else [p * (dur - 1.2) for p in (0.04, 0.21, 0.41, 0.58, 0.76, 0.93)]
    )
    for i, start in enumerate(starts):
        job.check()
        start += begin
        with stream(
            video, selection, 2, start, job, 3 if dur >= 10 else 20, stop=stop
        ) as frames:
            for k, img in enumerate(frames):
                job.check()
                if start + k / 2 >= stop:
                    break
                h, w = img.shape[:2]
                scale = min(1, 1280 / max(h, w))
                if scale < 1:
                    img = cv2.resize(
                        img,
                        (max(2, round(w * scale)), max(2, round(h * scale))),
                        interpolation=cv2.INTER_AREA,
                    )
                samples.append((start + k / 2, img, reader.boxes(img)))
        job.report(0.72 * (i + 1) / len(starts), "Dò vị trí phụ đề ở nhiều đoạn")
    found = band(samples)
    if not found:
        return None
    roi, indices = found
    # Compare neighboring readings at half-second intervals, not scene motion.
    from .proof import similar

    reads = []
    for i in indices:
        job.check()
        at, img, _ = samples[i]
        t, c, _ = reader.read(img, roi)
        if t and c >= 0.45:
            reads.append((at, t, c))
        job.report(
            0.72 + 0.27 * (i + 1) / len(samples), "Đọc thử và ước tính tốc độ đổi câu"
        )
    pairs = [(a[1], b[1]) for a, b in zip(reads, reads[1:]) if 0 < b[0] - a[0] <= 0.51]
    speed = (
        5
        if len(pairs) >= 2
        and sum(not similar(x, y) for x, y in pairs) >= len(pairs) * 0.45
        else 2
    )
    example = max(reads, key=lambda x: x[2], default=None)
    x, y, r, b = selection
    roi = (x, y + (b - y) * roi[1], r, min(b, y + (b - y) * roi[3]))
    return roi, speed, len(indices), len(samples), example


def flexible(reader, patch):
    """Find the strongest local color contrast and normalize foreground polarity."""
    from .proof import language
    from .viet_read import quality

    if min(patch.shape[:2]) < 5:
        return "", 0
    gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY)
    channels = [gray, *cv2.split(patch)]

    def contrast(a):
        return float(cv2.absdiff(a, cv2.GaussianBlur(a, (7, 7), 0)).mean())

    channel = max(channels, key=contrast)
    options = [gray]
    if contrast(channel) > 1.13 * contrast(gray):
        options.append(channel)
    choices = []
    for im in options:
        scale = min(4.0, max(1.0, 64 / len(im)))
        im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        _, mask = cv2.threshold(im, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        if mask.mean() < 127:
            im, mask = 255 - im, 255 - mask
        for v in (im, mask):
            t, c = reader.recognize(v)
            if t and quality(t, c) > 0.2:
                choices.append((quality(t, c) + 0.32 * language(t), t, c))
            if c >= 0.93 and language(t) > 0.68:
                break
    if not choices:
        return "", 0
    _, t, c = max(choices)
    return t, c
