"""Local multi-frame Vietnamese subtitle reading. No language generation."""

import re
from collections import Counter
import cv2
import numpy as np
from .proof import language, rank, words
from .viet_read import quality, letter_mask
from .frame_stream import stream

DEEP = "Việt • Đa khung"


def uncertain(text, score, threshold=0.8):
    return (
        score < max(0.90, threshold)
        or not words(text)
        or any(rank(w) < 0.30 for w in words(text))
        or bool(re.search(r'^[“"«]|[€†©®=|{}]', text))
    )


def choose(readings, temporal=False):
    items = [
        (re.sub(r"\.{3}(?=\w)", "... ", t.strip()), c)
        for t, c in readings
        if words(t) and c > 0.18
    ]
    if not items:
        return "", 0.0
    counts = Counter(tuple(words(t)) for t, c in items)

    def rate(pair):
        t, c = pair
        ws = words(t)
        merit = quality(t, c) + 0.73 * language(t) + 0.14 * min(rank(w) for w in ws)
        # Prefer common words when just one glyph varies in otherwise matching readings.
        for other, _ in items:
            ow = words(other)
            if len(ws) == len(ow):
                diff = [(a, b) for a, b in zip(ws, ow) if a != b]
                if (
                    len(diff) == 1
                    and rank(diff[0][1]) - rank(diff[0][0]) > 0.095
                    and rank(diff[0][1]) > 0.88
                ):
                    merit -= 0.09
                    break
        if t.startswith(('"', "“", "«")) and not t.endswith(('"', "”", "»")):
            merit -= 0.11
        if re.search(r"[?!][.:]|[€†©®]", t):
            merit -= 0.15
        return merit + min(2, counts[tuple(ws)] - 1) * (0.11 if temporal else 0.019)

    return max(items, key=rate)


def refine(reader, part, box, mask, best, threshold):
    if not uncertain(*best, threshold):
        return best
    x, y, r, b = box
    h = b - y
    patch = part[y:b, max(0, x - round(0.2 * h)) : r + round(0.2 * h)]
    if h < 7 or patch.shape[1] < 6:
        return best
    candidates = [best]
    if mask is not None:
        # Thin bold strokes while preserving the isolated dots and accents.
        ink = patch.min(axis=2)
        masks = [mask, letter_mask(ink, h, 215), letter_mask(ink, h, 235)]
    else:
        gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY)
        cut, _ = cv2.threshold(gray, 0, 255, cv2.THRESH_OTSU)
        masks = [letter_mask(gray, h, cut), letter_mask(255 - gray, h, 255 - cut)]
    for i, m in enumerate(masks):
        if m is None or cv2.countNonZero(255 - m) < 0.025 * m.size:
            continue
        if h < 38:
            m = cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        for k in (1, 2, 3) if i == 2 else (1, 2):
            a = m if k == 1 else cv2.dilate(m, np.ones((k, k), np.uint8))
            t, c = reader.recognize(a)
            if c >= 0.45 and len("".join(words(t))) >= 0.52 * len(
                "".join(words(best[0]))
            ):
                candidates.append((t, c))
    return choose(candidates)


def verify(rows, video, roi, engine, threshold, job):
    out = [r.copy() for r in rows]
    indices = [
        i
        for i, r in enumerate(rows)
        if r.get("incomplete") or uncertain(r["text"], r["confidence"], threshold)
    ]
    if not indices:
        return out
    start = rows[indices[0]]["start"]
    stop = min(rows[indices[-1]]["end"], video["duration"])
    if stop <= start:
        return out
    schedule = {}
    for i in indices:
        row = rows[i]
        a, b = row["start"], row["end"]
        for frac in (0.23, 0.5, 0.77):
            k = round((a + (b - a) * frac - start) * 10)
            if a <= start + k / 10 < b:
                schedule[k] = i
    votes = {}
    complete = {}
    with stream(video, roi, 10, start, job, stop=stop) as frames:
        for k, img in enumerate(frames):
            job.check()
            if k not in schedule:
                continue
            i = schedule[k]
            engine.last = engine.detail.previous = engine.detail.cached = None
            t, c, _ = engine.read(img, (0, 0, 1, 1), threshold)
            votes.setdefault(i, []).append((t, c))
            if t and not getattr(engine,"incomplete",False):
                complete.setdefault(i,[]).append((t,c))
            job.report(
                0.65 + 0.34 * k / max(1, 10 * (stop - start)),
                f"Đối chiếu khung hình • {len(votes)}/{len(indices)} câu",
            )
    for i, alts in votes.items():
        row = out[i]
        base = (row["text"], row["confidence"])
        from .multiline34 import fragment
        confirmed = complete.get(i,[])
        longer = [(s,p) for s,p in confirmed if p>=.55 and fragment(base[0],s)
                  and sum(words(s)==words(a) for a,_ in confirmed)>=2]
        if row.get("incomplete") and not longer:
            continue
        t, c = choose(longer or [base] + alts, True)
        if fragment(t,base[0]):
            continue
        if not t or (
            re.findall(r"\d+", base[0]) != re.findall(r"\d+", t) and base[1] >= 0.7
        ):
            continue
        if (
            words(t) != words(base[0])
            and sum(words(a) == words(t) for a, _ in alts) < 2
        ):
            continue
        if (
            language(t) + 0.015 < language(base[0])
            and base[1] >= 0.8
            and not uncertain(base[0], 1)
        ):
            continue
        row.pop("incomplete",None)
        row.update(text=t, original=t, confidence=c)
    return out

EN_DEEP = "Anh • Đa khung"

def english_vote(base, readings):
    def key(t):
        return tuple(re.findall(r"[a-z0-9']+",t.casefold()))
    from .multiline34 import fragment
    groups=Counter(key(t) for t,c in readings if c>=.4 and key(t) and not fragment(t,base[0]))
    if not groups:return base
    winner,n=groups.most_common(1)[0]
    if n<2 or list(groups.values()).count(n)>1:return base
    t,c=max(((t,c) for t,c in readings if key(t)==winner),key=lambda a:a[1])
    if base[1]>=.7 and re.findall(r'\d+',base[0])!=re.findall(r'\d+',t):return base
    return (t,c) if c>=base[1]-.15 else base

def verify_english(rows,video,roi,engine,threshold,job):
    out=[r.copy() for r in rows]
    if not rows:return out
    start=rows[0]['start'];stop=min(video['duration'],rows[-1]['end'])
    schedule={};votes={}
    for i,r in enumerate(rows):
        a,b=r['start'],r['end']
        for fraction in (.23,.5,.77):
            k=round((a+(b-a)*fraction-start)*10)
            if a<=start+k/10<b:schedule.setdefault(k,set()).add(i)
    if not schedule:return out
    with stream(video,roi,10,start,job,stop=stop) as frames:
        for k,img in enumerate(frames):
            job.check()
            if k not in schedule:continue
            engine.last=None
            t,c,_=engine.read(img,(0,0,1,1),threshold)
            for i in schedule[k]:votes.setdefault(i,[]).append((t,c))
            job.report(.65+.34*k/max(1,10*(stop-start)),f"English OCR • {len(votes)}/{len(rows)}")
    for i,readings in votes.items():
        row=out[i]
        t,c=english_vote((row['text'],row['confidence']),readings)
        row.update(text=t,original=t,confidence=c)
    return out
