"""Read Chinese captions separately from background and Vietnamese speech rules."""

import re
import cv2
import numpy as np

LANGS = ("Trung giản thể", "Trung phồn thể")
HAN = re.compile(r"[㐀-鿿豈-﫿]")


def bands(gray, cut=170):
    h, w = gray.shape
    dark = cv2.erode(gray, np.ones((9, 9), np.uint8))
    ink = (gray > cut).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(ink)
    x, y, width, height, area = stats.T
    border = np.bincount(labels.ravel(), weights=(dark < 110).ravel(), minlength=n)
    keep = (
        (width < max(72, w * 0.08))
        & (height < min(120, h * 0.94))
        & (area >= 3)
        & (border > area * 0.85)
    )
    keep[0] = False
    ink = keep.astype(np.uint8)[labels]

    def spans(active, delta):
        pts = np.where(active)[0]
        if pts.size:
            for group in np.split(pts, np.where(np.diff(pts) > delta)[0] + 1):
                yield int(group[0]), int(group[-1]) + 1

    out = []
    for top, bot in spans(ink.sum(1) >= max(3, ink.sum(1).max() * 0.06), 4):
        size = bot - top
        if size < 10 or size > 125:
            continue
        for l, r in spans(ink[top:bot].sum(0) > 0, size * 0.82):
            if r - l < size * 0.65:
                continue
            if abs((l + r) / w - 1) > 0.34:
                continue
            piece = ink[top:bot, l:r]
            density = piece.mean()
            if not 0.085 < density < 0.62:
                continue
            if piece.sum() < 42:
                continue
            score = piece.sum() / (1 + abs((l + r) / w - 1) * 5)
            out.append((score, top, l, r, bot, piece))
    return sorted(out, key=lambda a: -a[0])[:2]


def recognize(api, part):
    gray = cv2.min(part[:, :, 1], part[:, :, 2])
    found = []
    for cut in (170, 205):
        for _, top, l, r, bot, piece in bands(gray, cut):
            if any(
                min(bot, y) - max(top, x) > 0.5 * min(y - x, bot - top) and c >= 0.86
                for x, y, t, c in found
            ):
                continue
            best = ("", 0.0)
            for goal in (36, 52):
                scale = min(3, goal / len(piece))
                line = cv2.resize(
                    (1 - piece) * 255,
                    None,
                    fx=scale,
                    fy=scale,
                    interpolation=cv2.INTER_CUBIC,
                )
                im = cv2.copyMakeBorder(
                    line, 12, 12, 16, 16, cv2.BORDER_CONSTANT, value=255
                )
                api.SetImageBytes(
                    im.tobytes(), im.shape[1], im.shape[0], 1, im.shape[1]
                )
                text = re.sub(r"\s+", "", api.GetUTF8Text()).strip("*/|,~_\\[]")
                text = re.sub(r"(?<=[㐀-鿿])[.:_-](?=[㐀-鿿])", "", text).strip("-.")
                score = api.MeanTextConf() / 100
                count = len(HAN.findall(text))
                if not count or count < 0.7 * len(text) or score < 0.34:
                    continue
                if (
                    count == 1
                    and len(text) <= 2
                    and (
                        score < 0.55
                        or abs(l + r - gray.shape[1]) > 0.11 * gray.shape[1]
                    )
                ):
                    continue
                if score > best[1]:
                    best = text, score
                if score >= 0.86:
                    break
            if best[0]:
                found.append((top, bot, *best))
        if not found or min(f[3] for f in found) < 0.82:
            continue
        break
    if not found:
        return "", 0.0, 0.0
    selected = []
    for a, b, t, c in sorted(
        found, key=lambda f: f[3] + 0.02 * min(len(f[2]), 12), reverse=True
    ):
        if not any(min(b, y) > max(a, x) for x, y, _, _ in selected):
            selected.append((a, b, t, c))
    selected.sort()
    return (
        " ".join(t for _, _, t, c in selected),
        float(np.mean([c for _, _, t, c in selected])),
        selected[-1][0] / len(gray),
    )


def stabilize(rows):
    from difflib import SequenceMatcher

    out = []
    for r in rows:
        if not r["text"].strip():
            continue
        if (
            out
            and r["speaker"] == out[-1]["speaker"]
            and -0.001 <= r["start"] - out[-1]["end"] <= 0.25
        ):
            last = out[-1]
            a, b = last["text"], r["text"]
            similar = (
                min(len(a), len(b)) >= 5
                and SequenceMatcher(None, a, b).ratio() >= 0.78
                and re.findall(
                    r"[不没無无未别莫勿零一二三四五六七八九十百千万亿兩两\d]", a
                )
                == re.findall(
                    r"[不没無无未别莫勿零一二三四五六七八九十百千万亿兩两\d]", b
                )
                and (
                    min(last["confidence"], r["confidence"]) < 0.89
                    or min(last["end"] - last["start"], r["end"] - r["start"]) < 0.25
                )
            )
            # Brief partial OCR readings often share only the tail of the full caption.
            brief = min(last["end"] - last["start"], r["end"] - r["start"]) < 0.31
            tail = (
                min(len(a), len(b)) >= 5
                and a[-3:] == b[-3:]
                and min(last["confidence"], r["confidence"]) < 0.8
                and re.findall(
                    r"[不没無无未别莫勿零一二三四五六七八九十百千万亿兩两\d]", a
                )
                == re.findall(
                    r"[不没無无未别莫勿零一二三四五六七八九十百千万亿兩两\d]", b
                )
            )
            partial = (
                min(len(a), len(b)) >= 2
                and abs(len(a) - len(b)) >= 3
                and (a.startswith(b) or b.startswith(a))
                and brief
                and min(last["confidence"], r["confidence"]) < 0.9
                and not re.search(
                    "[不没無无未别莫勿零一二三四五六七八九十百千万亿兩两0-9]", a + b
                )
            )
            if a == b or similar or (brief and tail) or partial:
                winner = max(
                    [last, r],
                    key=lambda z: (
                        z["confidence"]
                        + 0.06 * min(1, z["end"] - z["start"])
                        + (0.07 * len(z["text"]) if partial else 0)
                    ),
                )
                out[-1] = dict(winner, start=last["start"], end=r["end"])
                continue
        out.append(r)
    return [
        r
        for r in out
        if r["end"] - r["start"] >= 0.32
        or r["confidence"] >= 0.72
        or (r["end"] - r["start"] >= 0.18 and r["confidence"] >= 0.60)
        or (
            len(r["text"]) == 1
            and r["confidence"] >= 0.55
            and r["end"] - r["start"] >= 0.15
        )
    ]


class StableReader:
    """Compare stationary strokes across frames, even when the scene behind them moves."""

    def __init__(self, api):
        self.api = api
        self.ref = None
        self.best = None
        self.count = 0

    def read(self, part):
        gray = cv2.min(part[:, :, 1], part[:, :, 2])
        ink = (gray > 167) & (cv2.erode(gray, np.ones((7, 7), np.uint8)) < 105)
        match = False
        if self.ref is not None and ink.shape == self.ref.shape:
            overlap = np.count_nonzero(self.ref & ink)
            match = overlap > 0.85 * self.ref.sum() and overlap > 0.72 * ink.sum()
        if (
            match
            and self.best
            and self.best[0]
            and (self.best[1] >= 0.89 or self.count >= 3)
        ):
            return self.best
        result = recognize(self.api, part)
        if not match:
            self.ref = ink
            self.count = 0
            self.best = result
        elif result[1] > self.best[1]:
            self.best = result
        self.count += 1
        return self.best
