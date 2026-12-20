"""Post-review cleanup. Preserve input dictionaries for Undo."""

import re
import unicodedata
from difflib import SequenceMatcher
from .finishing import GUARD, quality
from .proof import bare, words


def symbol_noise(text):
    text = unicodedata.normalize("NFC", text)
    chars = [
        c
        for c in text
        if not c.isspace() and not unicodedata.category(c).startswith("M")
    ]
    if not chars:
        return False
    if not any(c.isalnum() for c in chars):
        return True
    junk = sum(
        not c.isalnum() and c not in ".,!?…:;’'“-”–—«»()[]%\"-。，！？、：；「」《》"
        for c in chars
    )
    junk += len(re.findall(r"(?<!\d)%", "".join(chars)))
    # Long runs of punctuation are OCR garbage, but a normal ellipsis is valid.
    junk += sum(
        len(m.group()) for m in re.finditer(r"([.!?,…:;–—-])\1{3,}", "".join(chars))
    )
    return 5 * junk > 3 * len(chars)


def normalized(text):
    return " ".join(words(unicodedata.normalize("NFC", text)))


def repeated(a, b):
    if a["speaker"] != b["speaker"] or not 0 <= b["start"] - a["start"] <= 5:
        return False
    x, y = map(normalized, (a["text"], b["text"]))
    if min(len(x), len(y)) <= 50:
        return False
    if re.findall(r"\d+(?:[.,]\d+)?", a["text"]) != re.findall(
        r"\d+(?:[.,]\d+)?", b["text"]
    ):
        return False
    if x == y:
        return True

    def guard(t):
        return [w for w in t.split() if w in GUARD or w in ("chả", "chớ", "khỏi")]

    if guard(x) != guard(y):
        return False
    # A continuing subtitle may contain a previous line and a new sentence.
    if x.startswith(y + " ") or y.startswith(x + " "):
        return False
    if min(len(x), len(y)) < 0.75 * max(len(x), len(y)):
        return False
    match = SequenceMatcher(None, x, y, autojunk=False)
    if sum(m.size for m in match.get_matching_blocks()) <= 50 or match.ratio() < 0.85:
        return False
    for tag, i, j, u, v in SequenceMatcher(
        None, x.split(), y.split(), autojunk=False
    ).get_opcodes():
        if tag == "equal":
            continue
        old = "".join(x.split()[i:j])
        new = "".join(y.split()[u:v])
        if (
            bare(old) != bare(new)
            and SequenceMatcher(None, bare(old), bare(new)).ratio() < 0.6
        ):
            return False
    return True


def score(r):
    spelling, _ = quality(r)
    return (
        not r.get("uncertain", False),
        spelling,
        r["confidence"],
        r.get("status") == "approved",
    )


def after_review(rows, selected=None):
    result = []
    group = []

    def flush():
        if len(group) == 1:
            result.append(group[0])
        elif group:
            best = dict(
                max(group, key=score),
                start=group[0]["start"],
                end=max(r["end"] for r in group),
            )
            best.pop("anchor", None)
            best.pop("pace", None)
            result.append(best)
        group.clear()

    for i, r in enumerate(rows):
        if selected is not None and i not in selected:
            flush()
            result.append(r)
            continue
        if symbol_noise(r["text"]):
            continue
        if group and not (
            repeated(group[0], r) and (len(group) == 1 or repeated(group[-1], r))
        ):
            flush()
        group.append(r)
    flush()
    if not result:
        raise ValueError(
            "Tất cả các dòng đều bị lọc. Bảng cũ được giữ lại để kiểm tra."
        )
    return result
