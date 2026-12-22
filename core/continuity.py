import re
from difflib import SequenceMatcher
import numpy as np
import cv2


def words(s):
    return re.findall(r"\w+", s.casefold())


def equivalent(a, b):
    x, y = words(a), words(b)
    if not x or not y:
        return not x and not y
    if x == y:
        return True
    if len(x) != len(y) or re.findall(r"\d+", a) != re.findall(r"\d+", b):
        return False
    # A different word can change the meaning. Only tolerate minor OCR drift.
    diff = [(i, j) for i, j in zip(x, y) if i != j]
    return (
        len(diff) == 1
        and len(a) >= 14
        and min(map(len, diff[0])) >= 4
        and SequenceMatcher(None, *diff[0]).ratio() >= 0.8
    )


def combine(rows, enabled=True, rolling=True):
    result = []
    for entry in rows:
        row = entry.copy()
        if enabled and result:
            last = result[-1]
            gap = row["start"] - last["end"]
            if (
                row["start"] >= last["start"]
                and gap <= 0.35
                and last["speaker"] == row["speaker"]
            ):
                if (
                    rolling or words(last["text"]) == words(row["text"])
                ) and equivalent(last["text"], row["text"]):
                    last["end"] = max(last["end"], row["end"])
                    if last["confidence"] < row["confidence"]:
                        for k in ("text", "confidence", "original"):
                            last[k] = row[k]
                    continue
                if not rolling:
                    result.append(row)
                    continue
                # A rolling two-line caption may carry its last line forward.
                x, y = words(last["original"]), words(row["original"])
                for count in range(min(len(x), len(y) - 1), 2, -1):
                    if x[-count:] == y[:count] and len(" ".join(y[:count])) >= 11:
                        pos = list(re.finditer(r"\w+", row["original"]))[count].start()
                        row["text"] = row["original"][pos:]
                        row["confidence"] = min(0.65, row["confidence"])
                        break
        result.append(row)
    return result


class Screen:
    def __init__(self, engine, threshold):
        self.engine = engine
        self.threshold = threshold
        self.mask = self.last = None
        self.reads = self.hits = 0
        self.last_at = -10

    def read(self, img, at):
        # Select light letters with a dark local outline, including yellow text.
        b, g, r = cv2.split(img)
        ink = cv2.min(g, r)
        dark = cv2.erode(ink, np.ones((7, 7), np.uint8))
        mask = cv2.bitwise_and(
            cv2.inRange(ink, 158, 255), cv2.inRange(cv2.subtract(ink, dark), 58, 255)
        )
        if getattr(self.engine, "adaptive", False) or getattr(self.engine,"lang",None):
            # Reuse only identical images. A dark or colored subtitle can change without moving bright edges.
            return self.engine.read(img, (0, 0, 1, 1), self.threshold)
        if self.mask is not None and 0 < at - self.last_at < 1.5:
            total = cv2.countNonZero(mask)
            delta = cv2.countNonZero(cv2.absdiff(mask, self.mask))
            if (
                total >= 60
                and delta <= total * 0.035
                and self.last[0]
                and self.last[1] >= self.threshold
            ):
                self.hits += 1
                return self.last
        self.reads += 1
        self.last = self.engine.read(img, (0, 0, 1, 1), self.threshold)
        self.mask, self.last_at = mask, at
        return self.last
