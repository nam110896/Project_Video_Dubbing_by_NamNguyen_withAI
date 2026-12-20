"""Second pass for subtitle proofreading. Work on copies and retain the original group."""

from collections import Counter
from difflib import SequenceMatcher
import re
import cv2
import numpy as np
from .proof import bare, language, proposals, repair, words, rank
from .frame_stream import stream
from .ocr_engine import OCR


def polish(t, glossary=()):
    for src, dst in glossary:
        t = re.sub(
            r"(?<!\w)" + re.escape(src) + r"(?!\w)", lambda m: dst, t, flags=re.I
        )
    t = repair(t)
    # Only fix ambiguous accents in phrases with a supporting word.
    for pattern, replacement in (
        (r"\b(có) lê(?= (?:tôi|mình|anh|em|bạn|nó|chúng|đây|là|cậu)\b)", r"\1 lẽ"),
        (r"\b(tôi|mình|bạn|anh|em|nó|họ|con|chúng ta) sê\b", r"\1 sẽ"),
        (r"\b(con|bé|trẻ|cháu) ngoạn\b", r"\1 ngoan"),
        (r"\b(bữa|buổi) tôi(?= (?:nay|được|qua|ngon|lúc)\b)", r"\1 tối"),
        (r"\b(vui|hạnh) phuc\b", r"\1 phúc"),
        (r"\b(cảm|cám) on\b", r"\1 ơn"),
        (r"\b(xin) l[ôổố]i\b", r"\1 lỗi"),
        (r"\b(trở) vê\b", r"\1 về"),
        (r"\b(không|chưa) thê\b", r"\1 thể"),
        (r"\b(đi|tan) hoc\b", r"\1 học"),
        (r"\b(tại) s[âá]o\b", r"\1 sao"),
        (r"\b(hôm) n[àá]y\b", r"\1 nay"),
        (r"\b(ngày) h[ôo]m nay\b", r"\1 hôm nay"),
        (r"\b(bây) giơ\b", r"\1 giờ"),
        (r"\b(bắt) đâu(?= (?:làm|từ|đi|học)\b)", r"\1 đầu"),
    ):
        t = re.sub(pattern, replacement, t, flags=re.I)
    t = re.sub(r"\.{3}(?=[^\W\d_])", "... ", t)
    t = re.sub(r"([?!,])(?=[^\W\d_])", r"\1 ", t)
    if t and t[0].islower() and not re.search("[A-Z]", t[:3]):
        t = t[0].upper() + t[1:]
    return t


def broken(t):
    return bool(re.search("[€øñÿ†|{}\\\\©]", t)) or (
        len(words(t)) >= 3 and language(t) < 0.45
    )


def shape(img):
    g = cv2.min(img[:, :, 1], img[:, :, 2])
    stroke = (g > 180) & (cv2.erode(g, np.ones((9, 9), np.uint8)) < 95)
    n, lab, stat, _ = cv2.connectedComponentsWithStats((g > 180).astype("uint8"))
    x, y, w, h, a = stat.T
    edge = np.bincount(lab.ravel(), weights=stroke.ravel(), minlength=n)
    ok = (a >= 6) & (w < 100) & (h < 95) & (edge > 0.27 * a)
    ok[0] = False
    return ok[lab].astype(np.uint8)


def overlap(a, b):
    if a is None or b is None:
        return 0.0
    size = cv2.countNonZero(a) + cv2.countNonZero(b)
    return 2 * cv2.countNonZero(a & b) / size if size > 350 else 0.0


def sample(video, roi, rows, job):
    # Keep only small masks for consecutive cues and alternative OCR strings.
    hz = 6
    queries = {}
    for i, r in enumerate(rows):
        a, b = r["start"], min(r["end"], video["duration"])
        hard = broken(r["text"]) or language(r["text"]) < 0.62
        for f in (0.36, 0.63, 0.85) if hard else (0.63,):
            k = max(0, round((a + (b - a) * f) * hz))
            queries.setdefault(k, []).append((i, hard, f == 0.63))
    links = set()
    votes = {}
    engine = None
    last = None
    first = min(queries)
    end = max(queries)
    with stream(video, roi, hz, first / hz, job, limit=end - first + 1) as frames:
        for k, img in enumerate(frames, first):
            if k % 6 == 0:
                job.report(
                    (k - first) / max(1, end - first), "Đối chiếu nét chữ trên video"
                )
            if k not in queries:
                continue
            if img.shape[1] > 1280:
                img = cv2.resize(
                    img,
                    (1280, max(6, round(1280 * len(img) / img.shape[1]))),
                    interpolation=cv2.INTER_AREA,
                )
            for i, hard, center in queries[k]:
                if center:
                    mask = shape(img)
                    if (
                        last is not None
                        and last[0] == i - 1
                        and overlap(last[1], mask) > 0.82
                    ):
                        links.add(i)
                    last = (i, mask)
                if hard:
                    if engine is None:
                        engine = OCR("Việt tự động")
                    txt, c, _ = engine.read(img, (0, 0, 1, 1))
                    if txt and c > 0.5:
                        votes.setdefault(i, {}).update({k: txt})
    return links, votes


def parse_names(text):
    items = []
    for line in text.splitlines():
        if not line.strip():
            continue
        a, sep, b = line.partition("=")
        if not sep or not a.strip() or not b.strip():
            raise ValueError("Mỗi dòng cần có dạng chữ sai = chữ đúng.")
        items.append((a.strip(), b.strip()))
    return items


def review(rows, job, video=None, roi=None, glossary=(), titles=True):
    if not rows:
        return []
    links, votes = sample(video, roi, rows, job) if video else (set(), {})
    revised = []
    # Strip a repeated episode banner only if it is shown across several cues.
    titles_found = {}
    for i, r in enumerate(rows):
        m = re.search(
            r"(?i)(?<!\w)(?:tập|phần|episode)\s*(\d+)\s*:\s*.{3,}$", r["text"]
        )
        if m:
            titles_found[i] = (m.start(), m[1], bare(m[0]))
    for i, r in enumerate(rows):
        job.check()
        t = r["text"]
        if titles and i in titles_found:
            at, num, s = titles_found[i]
            near = [
                j
                for j in range(max(i - 5, 0), min(i + 6, len(rows)))
                if j in titles_found
                and titles_found[j][1] == num
                and abs(rows[j]["start"] - r["start"]) < 10
                and SequenceMatcher(None, titles_found[j][2], s).ratio() > 0.65
            ]
            if len(near) >= 3 and any(titles_found[j][0] > 0 for j in near):
                t = t[:at].strip()
        if (
            i in votes
            and broken(t)
            and i not in titles_found
            and not any(src.casefold() in t.casefold() for src, dst in glossary)
        ):
            variants = Counter(polish(v) for v in votes[i].values())
            for v, n in variants.most_common():
                if (
                    n >= 2
                    and not broken(v)
                    and language(v) > language(t) + 0.1
                    and re.findall(r"\d+", v) == re.findall(r"\d+", t)
                ):
                    t = v
                    break
        revised.append(dict(r, text=polish(t, glossary)))
    for i in sorted(links):
        a, b = revised[i - 1 : i + 1]
        if (
            not a["text"]
            or not b["text"]
            or a["speaker"] != b["speaker"]
            or abs(b["start"] - a["end"]) > 0.18
        ):
            continue
        if re.findall(r"\d+", a["text"]) != re.findall(r"\d+", b["text"]):
            continue
        if (
            i in titles_found
            and i - 1 in titles_found
            and titles
            and titles_found[i][1] == titles_found[i - 1][1]
            and len(words(a["text"])) == len(words(b["text"]))
            and len(words(a["text"])) >= 3
            and words(a["text"])[1:] == words(b["text"])[1:]
            and abs(language(a["text"]) - language(b["text"])) > 0.04
        ):
            a["text"] = b["text"] = max((a["text"], b["text"]), key=language)
        if broken(a["text"]) != broken(b["text"]):
            bad, good = (a, b) if broken(a["text"]) else (b, a)
            if language(good["text"]) > 0.61:
                bad["text"] = good["text"]
    out = []
    pos = 0
    for group, best in proposals(revised):
        g = rows[pos : pos + len(group)]
        pos += len(group)
        if best is not None:
            if len(g) == 1 and best["text"] == g[0]["text"]:
                best = g[0]
            else:
                best = dict(
                    best, status="ocr", confidence=min(best["confidence"], 0.74)
                )
        out.append((g, best))
    return out if any(b for _, b in out) else [([r], r) for r in rows]
