"""Contrast isolation and Vietnamese single-line recognition for outlined video captions."""

import re
from difflib import SequenceMatcher
import cv2
import numpy as np
from .subtitle_processor import clean


def letter_mask(gray, line_height, cut):
    # Reject large regions of scenery and retain small components such as tone marks.
    n, labels, stats, _ = cv2.connectedComponentsWithStats(
        (gray > cut).astype(np.uint8)
    )
    x, y, w, h, area = stats.T
    good = (
        (h <= line_height * 0.98)
        & (w < line_height * 1.65)
        & (area >= max(2, line_height**2 * 0.0008))
    )
    good &= (y > 0) & (y + h < gray.shape[0])
    good[0] = False
    if not good.any():
        return None
    table = np.where(good, 0, 255).astype("uint8")
    mask = table[labels]
    if np.count_nonzero(mask == 0) < line_height**2 * 0.022:
        return None
    return mask


def quality(text, score):
    if not any(c.isalpha() or c.isdigit() for c in text):
        return -1
    penalty = 0.10 * len(re.findall(r"[†©#|{}\\<>_=~™®^$]", text))
    penalty += 0.09 * sum(len(w) > 10 for w in text.split())
    penalty += 0.04 * len(re.findall("[a-zà-ỹ][A-Z]", text))
    penalty += 0.05 * len(re.findall(r"\w[.,:;!?]\w", text))
    return score - min(0.6, penalty)


class VietReader:
    def __init__(self, api):
        self.api = api
        self.cached = None
        self.previous = None

    def repeat(self, part, regions):
        if not regions:
            self.previous = None
            return False
        current = np.zeros(part.shape[:2], np.uint8)
        for (x, y, r, b), mask in regions.items():
            current[y:b, x:r] = 255 - mask
        if self.previous is not None and current.shape == self.previous.shape:
            delta = cv2.absdiff(current, self.previous)
            if cv2.countNonZero(delta) < 0.12 * cv2.countNonZero(current):
                # Reject localized changes, e.g. a countdown in an unchanged line.
                changed = cv2.boxFilter(delta, cv2.CV_32F, (15, 15))
                if changed.max() < 88:
                    return True
        self.previous = current
        return False

    def recognize(self, mask):
        a = cv2.copyMakeBorder(mask, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
        self.api.SetImageBytes(a.tobytes(), a.shape[1], a.shape[0], 1, a.shape[1])
        text = clean(self.api.GetUTF8Text())
        return text, self.api.MeanTextConf() / 100

    def line(self, part, box):
        x, y, r, b = box
        h = b - y
        if h < 5 or r - x < 6:
            return "", 0
        # Use the red and green channels together for both white and yellow glyphs.
        patch = part[
            max(0, y - round(h * 0.02)) : min(len(part), b + round(h * 0.02)),
            max(0, x - round(h * 0.15)) : r + round(h * 0.15),
        ]
        ink = cv2.min(patch[:, :, 1], patch[:, :, 2])
        scale = min(4, max(1, round(54 / h)))
        gray = cv2.resize(ink, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        # Estimate ink level from bright strokes rather than all background pixels.
        dark = cv2.erode(gray, np.ones((9, 9), np.uint8))
        strokes = gray[(gray >= 145) & (cv2.subtract(gray, dark) > 70)]
        if len(strokes) < 10:
            return "", 0
        bright = float(np.percentile(strokes, 90))
        candidates = []
        for frac in (0.78, 0.66, 0.86):
            cut = round(bright * frac)
            mask = letter_mask(gray, h * scale, cut)
            if mask is None:
                continue
            if not candidates and self.cached:
                old, answer = self.cached
                if old.shape == mask.shape and cv2.countNonZero(
                    cv2.absdiff(mask, old)
                ) < 0.018 * max(1, cv2.countNonZero(255 - mask)):
                    return answer
            if not candidates:
                first = mask
            t, c = self.recognize(mask)
            candidates.append((quality(t, c), t, c))
            if len(candidates) >= 2 and (
                candidates[0][1] == t or max(a[0] for a in candidates) >= 0.91
            ):
                break
        if not candidates:
            return "", 0
        if len({t for _, t, _ in candidates}) > 1 or re.search(
            r"\b(\w{3,})\s+\1\b", max(candidates)[1], re.I
        ):
            k = max(2, min(4, round(h * scale * 0.05)))
            for frac in (0.64, 0.78):
                m = letter_mask(gray, h * scale, round(bright * frac))
                if m is not None:
                    t, c = self.recognize(cv2.dilate(m, np.ones((k, k), np.uint8)))
                    candidates.append((quality(t, c), t, c))
        from .proof import language

        score, text, conf = max(
            candidates,
            key=lambda item: (
                item[0]
                + 0.54 * language(item[1])
                + 0.025 * sum(t == item[1] for _, t, _ in candidates)
            ),
        )
        if score < 0.25:
            return "", 0
        alternatives = [t for q, t, c in candidates if q >= score - 0.13 and t != text]
        if alternatives and any(
            SequenceMatcher(None, text, t).ratio() < 0.94 for t in alternatives
        ):
            conf = min(conf, 0.74)
        if re.search(r"\b(\w{3,})\s+\1\b", text, re.I):
            conf = min(conf, 0.72)
        answer = text, min(score, conf)
        self.cached = (first, answer)
        return answer


def outlined(part, limit=2):
    # Locate rows of bright, dark-bordered letters by their shared baseline.
    gray = cv2.min(part[:, :, 1], part[:, :, 2])
    n, lab, stats, _ = cv2.connectedComponentsWithStats((gray > 184).astype("uint8"))
    x, y, w, h, a = stats.T
    dark = cv2.erode(gray, np.ones((7, 7), np.uint8))
    edge = np.bincount(lab.ravel(), weights=(dark < 100).ravel(), minlength=n)
    valid = (edge > 0.29 * a) & (h >= 2) & (w >= 2) & (a >= 5) & (w < 100) & (h < 108)
    valid[0] = False
    body = valid & (h >= 10) & (a >= 42) & (w < 1.9 * h)
    out = []
    while body.sum() >= 4 and len(out) < limit:
        bottom = y + h
        hist = np.bincount(bottom[body], minlength=len(gray) + 1)
        peak = np.convolve(hist, [1, 1, 1, 1, 1], mode="same").argmax()
        main = body & (abs(bottom - peak) <= 2)
        if main.sum() < 4:
            break
        size = np.median(h[main])
        core = main & (h > size * 0.54) & (h < size * 1.65)
        if core.sum() < 6:
            break
        left = x[core].min()
        right = (x + w)[core].max()
        keep = (
            valid
            & (y >= peak - size * 2.08)
            & (bottom <= peak + size * 0.61)
            & (x >= left - size * 2)
            & (x + w <= right + size * 2)
        )
        body &= ~keep
        body &= ~main
        top = max(0, int(peak - size * 2.12))
        low = int(peak + size * 0.66)
        if keep.sum() < 4:
            continue
        l = max(0, int(x[keep].min()) - 3)
        r = int((x + w)[keep].max()) + 3
        if any(min(low, b) - max(top, t) > size * 0.56 for (_, t, _, b), _ in out):
            continue
        box = (l, top, min(gray.shape[1], r), min(len(gray), low))
        mask = np.where(keep, 0, 255).astype("uint8")[lab[top:low, l:r]]
        out.append((box, mask))
    return sorted(out, key=lambda b: b[0][1])
