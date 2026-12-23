"""One sliding-window pass that groups OCR readings of the same subtitle.

Used instead of duplicates317.consolidate by settings created from 3.1.10 on.
Older saved jobs keep the previous pass. Comparison copies never reach the
timeline: the kept text is always one of the readings, and guesses are only
offered as suggestions.

Score: difflib ratio 2*M/T on lower-cased NFC words joined by one space, where M
is the number of matching characters and T the length of both texts together.
"""
from collections import Counter
from difflib import SequenceMatcher
from functools import lru_cache
import re
import unicodedata

from .finishing import GUARD, stray_digit
from .proof import bare
from .smart_cleanup import NEG, NUM, conflict

WINDOW = 5        # seconds from the start of the first reading
THRESHOLD = .70   # candidates start exactly here
TOUCH = .15       # largest pause inside one displayed subtitle
SYMBOLS = str.maketrans({"†": "t", "ø": "o", "Ø": "O", "ñ": "n", "|": "l", "¡": "i"})
KEEP = set(GUARD) | set(NEG) | set(NUM)
VARIANTS = "OCR-70 • Nhiều bản đọc khác nhau, kiểm tra trước khi lưu"

# Vietnamese syllable shapes without tone marks. Used only to recognize damaged words.
ONSET = "ngh ng nh ch gh gi kh ph qu th tr b c d đ g h k l m n p r s t v x".split()
RHYME = set("""a ac ach ai am an ang anh ao ap at au ay ă ăc ăm ăn ăng ăp ăt â âc âm ân âng âp ât âu ây
e ec em en eng eo ep et ê êch êm ên ênh êp êt êu i ia ich iêc iêm iên iêng iêp iêt iêu im in inh ip it iu
o oa oac oach oai oam oan oang oanh oao oap oat oay oăc oăm oăn oăng oăt oc oe oen oeo oet oi om on ong ooc oong op ot
ô ôc ôi ôm ôn ông ôp ôt ơ ơi ơm ơn ơp ơt u ua uân uâng uât uây uc uê uêch uênh ui um un ung uơ up ut uy uya uych uyên uyêt uynh uyt uyu
uôc uôi uôm uôn uông uôp uôt ư ưa ưc ưi ưm ưn ưng ưt ươ ươc ươi ươm ươn ương ươp ươt ưu
y yêm yên yêng yêt yêu""".split())
TONES = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}


@lru_cache(maxsize=30000)
def plausible(word):
    """True for a well-formed Vietnamese syllable. This is spelling, not meaning."""
    marks = [c for c in unicodedata.normalize("NFD", word) if c in TONES]
    base = unicodedata.normalize("NFC", "".join(
        c for c in unicodedata.normalize("NFD", word) if c not in TONES))
    if len(marks) > 1:
        return False
    onset = next((o for o in ONSET if base.startswith(o)), "")
    for head in (onset, onset[:-1] if onset in ("gi", "qu") else onset, ""):
        rhyme = base[len(head):]
        if rhyme in RHYME:
            return not (re.search(r"(?:c|ch|p|t)$", rhyme) and marks and marks[0] not in ("\u0301", "\u0323"))
    return False


def folded(text):
    """Words of a comparison copy. Digits, negation and names are left as read."""
    text = unicodedata.normalize("NFC", text).translate(SYMBOLS).casefold()
    text = re.sub(r"(?<=[^\W\d_])[01](?=[^\W\d_])", lambda m: "o" if m[0] == "0" else "l", text)
    return re.findall(r"[^\W_]+", text)


def likeness(a, b):
    """Similarity of two readings, or 0 when they cannot be the same subtitle."""
    if a["speaker"] != b["speaker"] or not 0 <= b["start"] - a["start"] <= WINDOW:
        return 0
    if max(len(a["text"]), len(b["text"])) > 1500:
        return 0
    x, y = (" ".join(folded(r["text"])) for r in (a, b))
    if not x or not y or 2 * min(len(x), len(y)) < THRESHOLD * (len(x) + len(y)):
        return 0
    return SequenceMatcher(None, x, y, autojunk=False).ratio()


def percent(score):
    return f"{int(score * 100 + 1e-9)}%"  # never show 70% for a pair just below it


def one_edit(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    return a[i + 1:] == b[i + 1:] or a[i:] == b[i + 1:] or a[i + 1:] == b[i:]


def near(u, v):
    x, y = bare(u), bare(v)
    return x == y or (max(len(x), len(y)) > 1 and one_edit(x, y))


def same_ending(a, b):
    return ("?" in a) == ("?" in b) and ("!" in a) == ("!" in b)


def names(text):
    return [w for w in re.findall(r"[^\W_]+", text)[1:] if w[0].isupper()]


def clipped(a, b):
    """Return the complete reading when the other lost up to three edge words."""
    short, long = (a, b) if len(folded(a["text"])) < len(folded(b["text"])) else (b, a)
    s, t = short["text"].strip(), long["text"].strip()
    u, v = folded(s), folded(t)
    if len(u) < 6 or not 1 <= len(v) - len(u) <= 3:
        return None
    raw = re.findall(r"[^\W_]+", t)
    if v[:len(u)] == u:
        missing, shown = v[len(u):], raw[len(u):]
        evidence = t[-1:] in ".!…" and s[-1:].isalnum()
    elif v[-len(u):] == u:
        missing, shown = v[:-len(u)], raw[1:len(v) - len(u)]
        evidence = s[:1].islower() and t[:1].isupper()
    else:
        return None
    if not evidence or any(w in KEEP or not w.isalpha() for w in missing) or any(w[0].isupper() for w in shown):
        return None
    return long


def same_reading(a, b):
    """Pick a or b when the only differences are explained by OCR damage, else None."""
    left, right = a["text"], b["text"]
    x, y = folded(left), folded(right)
    if len(x) != len(y):
        return clipped(a, b) if ("?" in left) == ("?" in right) else None
    if len(x) < 4 or not same_ending(left, right):
        return None
    raw = [re.findall(r"[^\W_]+", s) for s in (left, right)]
    if any(len(r) != len(x) for r in raw):
        return None
    damaged = [0, 0]
    open_slots = []
    for i, (u, v) in enumerate(zip(x, y)):
        if u == v:
            continue
        if u.isdecimal() or v.isdecimal() or not near(u, v):
            return None
        if i and (raw[0][i][0].isupper() or raw[1][i][0].isupper()):
            return None  # a name; the user decides
        good = plausible(u), plausible(v)
        if good[0] == good[1]:
            open_slots.append((u, v))
        else:
            damaged[good[0]] += 1  # index 0 counts damage in a, 1 in b
    if open_slots:
        gap = abs(a["confidence"] - b["confidence"])
        if (len(open_slots) > 1 or len(x) < 5 or gap < .08 or min(a["confidence"], b["confidence"]) >= .8
                or bare(open_slots[0][0]) != bare(open_slots[0][1]) or set(open_slots[0]) & KEEP):
            return None
        chosen = a if a["confidence"] > b["confidence"] else b
        return chosen if damaged[chosen is b] <= damaged[chosen is a] else None
    if damaged[0] == damaged[1]:
        return a if a["confidence"] >= b["confidence"] else b
    return a if damaged[0] < damaged[1] else b


def swapped_word(left, right, ranked):
    """Both readings hold a different, well-formed word (gà / gái): not proof of OCR damage."""
    from .proof import rank
    x, y = folded(left), folded(right)
    return len(x) == len(y) and any(
        bare(u) != bare(v) and plausible(u) and plausible(v)
        and not (ranked and min(rank(u), rank(v)) < .25) for u, v in zip(x, y))


def variant(a, b):
    """Two damaged readings that may belong to one burst. Meaningful changes are refused."""
    left, right = a["text"], b["text"]
    x, y = folded(left), folded(right)
    if min(len(x), len(y)) < 5 or abs(len(x) - len(y)) > 1 or ("?" in left) != ("?" in right):
        return False
    if names(left) != names(right) or not near(x[0], y[0]):
        return False
    if len(x) == len(y):
        # An accent-only slip in a negation is still one utterance, but stays flagged.
        y = [u if bare(u) == bare(v) else v for u, v in zip(x, y)]
        for u, v in zip(x, y):
            if u != v and not near(u, v) and min(len(u), len(v)) >= 3 and SequenceMatcher(
                    None, bare(u), bare(v)).ratio() < .5:
                return False
    elif min(len(x), len(y)) < 7 or min(a["confidence"], b["confidence"]) >= .8:
        return False
    else:
        # Different word counts: line the words up without their accents.
        ops = SequenceMatcher(None, [bare(w) for w in x], [bare(w) for w in y], autojunk=False).get_opcodes()
        y = [w for tag, i, j, k, l in ops for w in (x[i:j] if tag == "equal" else y[k:l])]
    if conflict(" ".join(x), " ".join(y)):
        return False
    if [w for w in x if w in GUARD] != [w for w in y if w in GUARD]:
        return False
    return SequenceMatcher(None, x, y, autojunk=False).ratio() >= THRESHOLD


def burst(readings):
    """Enough separate evidence that a run of readings is one unstable subtitle?"""
    if len(readings) < 3 or len({r["text"] for r in readings}) < 2:
        return False
    texts = [folded(r["text"]) for r in readings]
    repeats = any(texts[i] == texts[k] and any(t != texts[i] for t in texts[i + 1:k])
                  for i in range(len(texts)) for k in range(i + 2, len(texts)))
    low = sum(r["confidence"] < .85 for r in readings)
    aligned = len(set(map(len, texts))) == 1
    columns = [set(c) for c in zip(*texts) if len(set(c)) > 1] if aligned else []
    close = aligned and all(near(u, v) for c in columns for u in c for v in c)
    if close and (repeats or low >= 2):
        return True
    if any(r["end"] - r["start"] > 1.5 for r in readings) or low < 2:
        return False
    if len({r["text"] for r in readings}) < 3 or min(r["confidence"] for r in readings) >= .8:
        return False
    # One changing slot can be a real list, for example different colors.
    return not aligned or len(columns) >= 2


def pick(readings):
    """Best existing reading: least damage, widest agreement, then OCR confidence."""
    texts = [folded(r["text"]) for r in readings]
    votes = Counter(w for t in texts for w in set(t))

    def key(n):
        words = texts[n]
        return (-sum(not w.isdecimal() and not plausible(w) for w in words),
                sum(votes[w] for w in words) / max(1, len(words)),
                readings[n]["confidence"], len(words))
    return readings[max(range(len(readings)), key=key)]


def suggestion(text):
    """Common o/ơ-for-a confusions in pronouns. Offered for review, never applied."""
    text = re.sub(r"(?i)\b(và|của|với|cho|là|để) (?:tơ|tgo|tq)(?=\s*[,.?!]|$)", r"\1 ta", text)
    return re.sub(r"(?i)(?<=[^\W\d_] )ơi(?= [^\W\d_])", "ai", text)


def consolidate(decisions, ranked, job, similar):
    """Group in time order. Confirmed noise may be crossed; speech, roles and locks may not."""
    from .duplicates317 import prefer
    from .restore314 import clarity

    def usable(d):
        return d["best"] and not d.get("locked314") and not any(r.get("incomplete") for r in d["group"])

    def score(r):
        c = r.get("confidence", 1)
        return (clarity(r, r["text"]) if ranked else c, c, len(r["text"]))

    def settle(first, best, r, reach):
        """Return the reading to keep, or None when this pair needs a person."""
        # Time covered by confirmed noise counts as continuous display.
        a, head = (dict(q, end=max(q["end"], reach)) for q in (best, first))
        if (similar(a, r, ranked) and similar(head, r, ranked)
                and not swapped_word(a["text"], r["text"], ranked)
                and not swapped_word(head["text"], r["text"], ranked)):
            if stray_digit(a["text"], r["text"]):
                return r
            if stray_digit(r["text"], a["text"]):
                return best
            return r if score(r) > score(a) else best
        if likeness(first, r) < THRESHOLD or likeness(best, r) < THRESHOLD:
            return None
        chosen = prefer(a, r, ranked)
        if chosen is None and r["start"] - reach <= TOUCH and same_reading(head, r):
            chosen = same_reading(a, r)
        return None if chosen is None else r if chosen is r else best

    out = []
    used = set()
    for i, d in enumerate(decisions):
        if job and i % 100 == 0:
            job.check()
        if i in used:
            continue
        out.append(d)
        if not usable(d):
            continue
        first = best = d["best"]
        reach = first["end"]
        members, sure = [(i, first, first)], 1
        touching = True
        for k in range(i + 1, len(decisions)):
            other = decisions[k]
            r = other["best"]
            if other["group"][0]["start"] - first["start"] > WINDOW:
                break
            if r is None:
                noise = other["group"][0]
                if noise["start"] - reach <= TOUCH:
                    reach = max(reach, noise["end"])
                continue
            if not usable(other) or r["speaker"] != first["speaker"]:
                break
            kept = settle(first, best, r, reach) if sure == len(members) else None
            touching = touching and abs(r["start"] - reach) <= TOUCH
            if kept is not None:
                best = kept
                sure += 1
            elif not (touching and r["end"] - first["start"] <= WINDOW + 1e-6
                      and likeness(first, r) >= THRESHOLD
                      and variant(first, r) and variant(members[-1][1], r)):
                break
            members.append((k, r, best))
            reach = max(reach, r["end"])
        unstable = sure < len(members) and burst([r for _, r, _ in members])
        if unstable:
            best = pick([r for _, r, _ in members])
        else:
            members = members[:sure]
        if len(members) < 2:
            continue
        for k, r, _ in members[1:]:
            other = decisions[k]
            used.add(k)
            d["group"].extend(other["group"])
            d["codes"].extend(other["codes"])
            d["flags"].extend(other["flags"])
        scores = [likeness(first, r) for _, r, _ in members[1:]]
        d["score3110"] = min(scores)
        d["best"] = dict(first, text=best["text"], confidence=best.get("confidence", 1),
                         end=max(r["end"] for _, r, _ in members), status="ocr")
        d["best"].pop("pace", None)
        d.update(apply=True, proposed=best["text"], suggestion="")
        d["codes"] = list(dict.fromkeys(d["codes"] + ["OCR ≥70% • giữ mốc đầu"]))
        d["flags"] = list(dict.fromkeys(d["flags"]))
        if unstable:
            d["flags"].append(VARIANTS)
            guess = suggestion(best["text"])
            if guess != best["text"]:
                d.update(proposed=guess, suggestion="Gợi ý • " + guess)
        if all("id" in q for q in d["group"]):
            d["best"]["source_ids"] = [n for q in d["group"] for n in q.get("source_ids", [q["id"]])]
    return out


def flag_pairs(decisions):
    """Show the remaining similar neighbours on both sides, noise in between or not."""
    last = None
    for d in decisions:
        if not d["best"]:
            continue
        if last is not None:
            score = likeness(last["best"], d["best"])
            if score >= THRESHOLD:
                for side, other in ((last, d), (d, last)):
                    side["score3110"] = max(score, side.get("score3110", 0))
                    side["flags"].append(f"OCR-70 • {percent(score)} • {other['best']['start']:.3f}s")
                    side["flags"] = list(dict.fromkeys(side["flags"]))
        last = d


AD = re.compile(r"(?i)\b(?:đăng ký kênh|like và (?:share|subscribe|đăng ký)|subscribe|vietsub(?:bed)? (?:by|bởi)|"
                r"phụ đề (?:được thực hiện )?(?:bởi|bởi nhóm)|nhóm dịch|xem phim (?:tại|trên)|fanpage|telegram|zalo)\b")
REPEATED = "OCR-LẶP • Dòng lặp ở nhiều cảnh, có thể là tiêu đề hoặc watermark"
ADVERT = "OCR-QC • Nghi quảng cáo, kiểm tra trước khi bỏ"


def recurring(rows):
    """Map row index to 'ad' or 'title' for text that comes back across distant scenes.

    Ordinary sentences also repeat, so repetition alone only asks for a review.
    """
    seen = {}
    for i, r in enumerate(rows):
        key = " ".join(folded(r["text"]))
        if key:
            seen.setdefault(key, []).append(i)
    marks = {}
    for places in seen.values():
        scenes, last = 0, None
        for i in places:
            if last is None or rows[i]["start"] - last >= 30:
                scenes += 1
                last = rows[i]["start"]
        text = rows[places[0]]["text"]
        if AD.search(text):
            marks.update((i, "ad" if scenes >= 3 else "maybe") for i in places)
        elif scenes >= 3 and (re.match(r"(?i)(?:tập|episode|phần|chương)\s*\d+", text)
                              or (len(folded(text)) >= 3 and text[-1:].isalnum())):
            marks.update((i, "title") for i in places)
    return marks
