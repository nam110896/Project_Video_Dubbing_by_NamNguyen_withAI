"""Conservative local suggestions and end-of-video timing."""

import re
from difflib import SequenceMatcher
from .proof import words, bare, rank, language, repair
from .subtitle_processor import clean

SYMBOLS = '".=!?“”„…'
GUARD = set(
    "không chưa chẳng đừng chớ có đã đang sẽ phải trái trước sau trên dưới tôi em anh chị mẹ bố họ hắn bạn một hai ba bốn năm sáu bảy tám chín mười ít nhiều đi về được mất còn hết thích ghét mua bán đồng ý".split()
)


def strip_symbols(text, symbols=SYMBOLS):
    result = []
    for i, ch in enumerate(text):
        if ch in symbols and not (
            ch == "."
            and i
            and i + 1 < len(text)
            and text[i - 1].isdigit()
            and text[i + 1].isdigit()
        ):
            result.append(" ")
        else:
            result.append(ch)
    return re.sub(r"\s+([,;:])", r"\1", clean("".join(result))).strip()


def close_match(a, b):
    from .multiline34 import fragment
    if fragment(a["text"],b["text"]) or fragment(b["text"],a["text"]):
        return False
    if a["speaker"] != b["speaker"] or not (
        a["start"] <= b["start"] <= a["end"] + 0.35
    ):
        return False
    x, y = words(a["text"]), words(b["text"])
    if not x or not y:
        return False
    if x == y:
        return True
    if re.findall(r"\d+(?:[.,]\d+)?", a["text"]) != re.findall(
        r"\d+(?:[.,]\d+)?", b["text"]
    ):
        return False
    if min(len(x), len(y)) < 3:
        return False
    if [w for w in words(repair(a["text"])) if w in GUARD] != [
        w for w in words(repair(b["text"])) if w in GUARD
    ]:
        return False
    if len(x) != len(y) and (x == y[: len(x)] or y == x[: len(y)]):
        return False
    if len(x) == len(y):
        for u, v in zip(x, y):
            if (
                bare(u) != bare(v)
                and min(rank(u), rank(v)) > 0.5
                and SequenceMatcher(None, bare(u), bare(v)).ratio() < 0.66
            ):
                return False
    return (
        SequenceMatcher(None, " ".join(x), " ".join(y), autojunk=False).ratio() > 0.70
    )


def quality(row):
    s = row["text"]
    penalties = sum(a != b for a, b in zip(words(s), words(repair(s))))
    return (
        3 * language(s)
        + 0.35 * row["confidence"]
        - 0.24 * penalties
        - 0.15 * len(re.findall("[€†øñÿ|_]", s)),
        row["end"] - row["start"],
    )


def suggest(rows, symbols="", merge=True):
    groups = []
    for r in rows:
        if (
            merge
            and groups
            and close_match(groups[-1][-1], r)
            and close_match(dict(groups[-1][0], end=groups[-1][-1]["end"]), r)
        ):
            groups[-1].append(r)
        else:
            groups.append([r])
    result = []
    for g in groups:
        best = max(g, key=quality) if len(g) > 1 else g[0]
        t = strip_symbols(best["text"], symbols) if symbols else best["text"]
        if not t:
            t = best["text"]
        if len(g) > 1 or t != best["text"]:
            best = dict(
                best,
                text=t,
                start=g[0]["start"],
                end=max(r["end"] for r in g),
                confidence=min(0.74, best["confidence"]),
                status="ocr",
            )
        result.append((g, best))
    return result


def extend_last(rows, paths, duration, fade=0):
    import soundfile as sf

    if not rows or not paths:
        return rows
    last = rows[-1]
    required = last["start"] + sf.info(str(paths[-1])).duration
    if required <= last["end"] or last["start"] >= duration:
        return rows
    return rows[:-1] + [dict(last, end=round(required + max(0.12, fade + 0.05), 3))]


def extended_video(v, rows):
    if rows and rows[-1]["end"] > v["duration"]:
        return dict(v, source_duration=v["duration"], duration=rows[-1]["end"])
    return v


def ocr_fix(s):
    import unicodedata

    s = unicodedata.normalize("NFC", s)
    return s.replace("1ø", "lo").replace("ø", "o").replace("Ø", "O").replace("†", "t")


def junk_line(s):
    from .vietcheck import noisy

    compact = "".join(s.split())
    if compact.isnumeric():
        return True
    units = words(s)
    letters = "".join(units)
    if len(letters) < 3 or len(letters) * 2 < len(compact) or noisy(s):
        return True
    if len(units) >= 3 and sum(len(w) == 1 for w in units) >= max(3, 0.75 * len(units)):
        return True
    if len(letters) == 3 and (
        len(units) > 1
        or (letters.isascii() and not letters.isdecimal() and rank(letters) < 0.5)
    ):
        return True
    if (
        len(letters) <= 6
        and len(units) >= 2
        and all(len(w) <= 3 and rank(w) < 0.5 for w in units)
    ):
        return True
    if (
        len(units) >= 5
        and sum(
            len(w) == 1 or any(c.isdigit() for c in w) and not w.isdecimal()
            for w in units
        )
        > 0.65 * len(units)
        and language(s) < 0.5
    ):
        return True
    return False


def norm_ocr(s):
    return " ".join(words(bare(s)))


def likeness(a, b):
    x, y = norm_ocr(a), norm_ocr(b)
    if not x or not y:
        return 0
    return max(
        SequenceMatcher(None, x, y, autojunk=False).ratio(),
        SequenceMatcher(None, y, x, autojunk=False).ratio(),
    )


def mangled(s):
    return bool(re.search(r"[*@#^]|[a-z][A-Z]{2,}|[^\W\d_]{12,}", s))


def stray_digit(damaged, clean_text):
    # Only accept an isolated extra digit attached to a lowercase word
    # inside an otherwise identical sentence. Preserve quantities and codes.
    if re.search(r"\d", clean_text) or len(re.findall(r"\d", damaged)) != 1:
        return False
    match = re.search(r"(?<=\s)([^\W\d_]{4,})[0-9](?=\s)", damaged)
    if not match or not match[1].islower() or not re.search("[aeiouy]", bare(match[1])):
        return False
    fixed = damaged[: match.end() - 1] + damaged[match.end() :]
    return words(fixed) == words(clean_text)


def same_dialogue(a, b):
    from .multiline34 import fragment
    if fragment(a,b) or fragment(b,a):
        return False
    x, y = words(a), words(b)
    if x == y and re.findall(r"\d+(?:[.,]\d+)?", a) == re.findall(
        r"\d+(?:[.,]\d+)?", b
    ):
        return True
    negative = {"không", "chưa", "chẳng", "đừng", "chớ", "chả"}
    if min(len(x), len(y)) < 3 or [w for w in x if w in negative] != [
        w for w in y if w in negative
    ]:
        return False

    def digits(s):
        return re.findall(r"\d+(?:[.,]\d+)?", s)

    from .smart_cleanup import conflict, broken

    if not (stray_digit(a, b) or stray_digit(b, a)) and conflict(a, b):
        return False
    if not (stray_digit(a, b) or stray_digit(b, a)):
        for u, v in zip(a.split(), b.split()):
            if (
                u != v
                and len(u) >= 4
                and len(v) >= 4
                and u[0].isupper()
                and v[0].isupper()
                and rank(u.lower()) < 0.3
                and rank(v.lower()) < 0.3
            ):
                return False
    if digits(a) != digits(b):
        if (
            min(len(x), len(y)) >= 7
            and broken(a) != broken(b)
            and likeness(a, b) >= 0.91
            and re.search(r"[ñöŸ§‡]|[a-zA-Z]\d+[^\W\d_]", a + " " + b)
        ):
            return True
        if stray_digit(a, b) or stray_digit(b, a):
            return True
        # A single spurious digit after a damaged OCR word is not a quantity.
        if not any(
            mangled(s)
            and re.search(r"\s\d\s*$", s)
            and digits(s) == [s.strip()[-1]]
            and not digits(other)
            for s, other in ((a, b), (b, a))
        ):
            return False
    similarity = likeness(a, b)
    if (
        min(len(x), len(y)) >= 4
        and min(len(x), len(y)) < 0.8 * max(len(x), len(y))
        and similarity < 0.88
    ):
        return False
    if similarity < 0.70:
        return False
    # Avoid matching distinct sentences with only a common prefix.
    if not (mangled(a) or mangled(b)):
        if similarity < 0.84 and [w for w in x if w in GUARD] != [
            w for w in y if w in GUARD
        ]:
            return False
        if not set(norm_ocr(a).split()[-3:]).intersection(norm_ocr(b).split()[-3:]):
            return False
        if len(x) == len(y):
            delta = [(u, v) for u, v in zip(x, y) if u != v]
            if (
                len(delta) == 1
                and all(rank(w) > 0.65 for w in delta[0])
                and (
                    similarity < 0.90 or len(x) < 8 or all(w in GUARD for w in delta[0])
                )
            ):
                return False
    return True


def clarity(row, text):
    tokens = words(text)
    damage = sum(
        len(w) > 9 or (not w.isdigit() and any(c.isdigit() for c in w)) for w in tokens
    )
    return (
        language(text)
        + min(12, len(tokens)) * 0.009
        + 0.015 * row.get("confidence", 1)
        - 0.34 * mangled(text)
        - 0.28 * bool(re.search("[ñöŸ§‡]", text))
        - 0.16 * damage
        - 0.04 * len(re.findall("[†øØ]", row["text"]))
        - 0.06 * abs(text.count("(") - text.count(")"))
    )


def _filter_dialogue(rows, symbols=SYMBOLS, merge=True, keep_short=False):
    """Preview each duplicate set as one reversible edit at its earliest slot."""
    recent = []
    result = []
    for row in rows:
        from .chinese import HAN

        if HAN.search(row["text"]):
            result.append(([row], row))
            continue
        raw = ocr_fix(row["text"])
        text = strip_symbols(raw, symbols) if symbols else raw
        index = len(result)
        result.append(([row], None))
        from .smart_cleanup import SHORT

        if (
            (keep_short and text.isalpha() and len(text) <= 2)
            or text.casefold() in SHORT
            or re.fullmatch(r"\d+(?:[.,]\d+)?%", text)
        ):
            result[index] = (
                [row],
                row if text == row["text"] else dict(row, text=text),
            )
            continue
        if (
            junk_line(raw)
            or "".join(text.split()).isnumeric()
            or sum(c.isalnum() for c in text) < 3
        ):
            continue
        if merge:
            start = round(row["start"] * 1000)
            recent = [item for item in recent if start - item[0] <= 5000]
            score = clarity(row, raw)
            matches = [
                item
                for item in recent
                if item[1]["speaker"] == row["speaker"]
                and item[1]["start"] <= row["start"]
                and same_dialogue(item[2], raw)
            ]
            if matches:
                result[index] = None
                # Keep the scoring and five-second comparison window independent
                # of the earlier timestamp that the viewer will see.
                incumbent = max(matches, key=lambda item: item[3])
                if incumbent[3] >= score or stray_digit(raw, incumbent[2]):
                    if not stray_digit(incumbent[2], raw):
                        result[incumbent[4]][0].append(row)
                        continue
                slot = min(item[4] for item in matches)
                members = result[slot][0]
                for item in matches:
                    if item[4] != slot:
                        members.extend(result[item[4]][0])
                        result[item[4]] = None
                    recent.remove(item)
                members.append(row)
                result[slot] = (members, dict(row, text=text, status="ocr"))
                recent.append((round(row["end"] * 1000), row, raw, score, slot))
                continue
            recent.append((round(row["end"] * 1000), row, raw, score, index))
        result[index] = (
            [row],
            row if text == row["text"] else dict(row, text=text, status="ocr"),
        )

    output = []
    for entry in result:
        if entry is None:
            continue
        group, best = entry
        if len(group) > 1:
            group.sort(key=lambda r: r["start"])
            first = group[0]
            # A deleted row's old alignment must not move the new line back.
            best = dict(
                first,
                text=best["text"],
                confidence=best["confidence"],
                status="ocr",
                start=first["start"],
            )
            best.pop("anchor", None)
            best.pop("pace", None)
            if not any(r.get("bo_locked") for r in group):
                best["end"] = max(r["end"] for r in group)
        output.append((group, best))
    # Do not stretch a merged line over an intervening speaker or a row
    # that the user may choose to keep in the preview.
    for (group, best), (following, _) in zip(output, output[1:]):
        if len(group) > 1:
            best["end"] = max(group[0]["end"], min(best["end"], following[0]["start"]))
    return output


def filter_dialogue(rows, symbols=SYMBOLS, merge=True, keep_short=False):
    """Return original rows for undo, with improved text used only for scoring/output."""
    from .smart_cleanup import prepare

    working, _ = prepare(rows, merge)
    source = {id(r): original for r, original in zip(working, rows)}
    return [
        ([source[id(r)] for r in group], best)
        for group, best in _filter_dialogue(working, symbols, merge, keep_short)
    ]
