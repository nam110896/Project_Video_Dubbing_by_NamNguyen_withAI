import re, unicodedata
from difflib import SequenceMatcher


def clean(s):
    return re.sub(
        r"\s+",
        " ",
        unicodedata.normalize("NFC", s).replace("\u200b", "").replace("\ufffd", ""),
    ).strip()


def alike(a, b):
    x, y = a.casefold(), b.casefold()
    if x == y:
        return True
    if min(len(x), len(y)) < 8 or re.findall(r"\d+", x) != re.findall(r"\d+", y):
        return False
    return SequenceMatcher(None, x, y, autojunk=False).ratio() >= 0.91


def cue(start, end, text, confidence=1.0, speaker="A", approved=False):
    return dict(
        start=round(start, 3),
        end=round(end, 3),
        original=text,
        text=text,
        confidence=round(confidence, 4),
        speaker=speaker,
        status="approved" if approved else "ocr",
    )
