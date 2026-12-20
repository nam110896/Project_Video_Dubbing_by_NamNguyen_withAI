"""Offline Vietnamese word ranking, adjacent cue alignment and review proposals."""

import json, math, re, unicodedata
from functools import lru_cache
from difflib import SequenceMatcher
from config.settings import MODELS
from .subtitle_processor import clean


@lru_cache(maxsize=1)
def model():
    return json.loads((MODELS / "viet_rank.json").read_text("utf8"))


def bare(s):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", s.casefold().replace("đ", "d"))
        if not unicodedata.combining(c)
    )


def words(t):
    return re.findall(r"[^\W_]+", t.casefold())


@lru_cache(maxsize=30000)
def rank(w):
    if w.isdecimal():
        return 0.9
    m = model()
    f = m["freq"].get(w, 0)
    features = [
        f,
        bool(f),
        bool(re.search("[øñÿ†ƒ€]", w)),
        len(w) > 7,
        not re.search("[aeiouy]", bare(w)),
    ]
    z = m["bias"] + sum(a * b for a, b in zip(m["coef"], features))
    return 1 / (1 + math.exp(-z))


def language(t):
    ws = words(t)
    return sum(rank(w) for w in ws) / max(1, len(ws))


def noise(t, duration, score):
    tok = words(t)
    s = "".join(tok)
    if not s:
        return True
    if (
        s
        in "ừ ừm à ạ ơ ồ ờ ủa hả hừ ừu ơi ừh dạ vâng đi mẹ ba bố em ai có ô ê a á ôi im hả gì này này ừm ừm ok ha ê ơ à ừ nhỉ".split()
    ):
        return False
    if len(t) > 18 and sum(not (c.isspace() or c.isalnum()) for c in t) > 0.28 * len(t):
        return True
    if len(s) == 1 and duration < 0.96 and not s.isdigit():
        return True
    if len(s) <= 3 and duration < 0.24 and score < 0.8:
        return True
    if len(s) <= 3 and (duration <= 0.22 or (duration < 0.95 and score < 0.74)):
        return (
            len(s) == 1
            or any(c.isdigit() for c in s)
            or rank(s) < 0.25
            or not re.search("[aeiouy]", bare(s))
        )
    return False


def similar(a, b):
    x, y = words(a), words(b)
    if not x or not y:
        return False
    if x == y:
        return True
    if re.findall(r"\d+", a) != re.findall(r"\d+", b):
        return False
    if min(len(x), len(y)) < 3 or abs(len(x) - len(y)) > 1:
        return False
    # Reject changes in negation, pronouns and quantities.
    protect = set(
        "không chưa chẳng đừng có tôi anh em nó họ hắn chị con ta bạn đã sẽ đang một hai ba bốn năm sáu bảy tám chín mười trái phải".split()
    )
    if [w for w in x if w in protect] != [w for w in y if w in protect]:
        if len(x) != len(y) or any(
            u != v
            and bare(u) != bare(v)
            and {u, v} != {"com", "con"}
            and (u in protect or v in protect)
            and rank(u) > 0.38
            and rank(v) > 0.38
            for u, v in zip(x, y)
        ):
            return False
    raw = SequenceMatcher(None, " ".join(x), " ".join(y), autojunk=False).ratio()
    norm = SequenceMatcher(
        None, bare(" ".join(x)), bare(" ".join(y)), autojunk=False
    ).ratio()
    if len(x) == len(y):
        diff = [(u, v) for u, v in zip(x, y) if u != v]
        if (raw < 0.9 or len(diff) == 1) and any(
            bare(u) != bare(v)
            and rank(u) > 0.5
            and rank(v) > 0.5
            and SequenceMatcher(None, bare(u), bare(v)).ratio() < 0.66
            for u, v in diff
        ):
            return False
        if len(diff) == 1 and norm == 1 and len(x) >= 4:
            return True
    if min(len(a), len(b)) < 15:
        return False
    return raw >= 0.84 and norm >= 0.88 or raw >= 0.79 and norm >= 0.94


def merit(r):
    t = r["text"]
    return (
        2.5 * language(t)
        + 0.22 * r["confidence"]
        + 0.055 * min(2, r["end"] - r["start"])
        - 0.12 * len(re.findall("[øñÿ†ƒ€|_]", t))
        - 0.09 * (t.count('"') % 2)
    )


# Restrict automatic repairs to frequent OCR confusions in context.
PAIRS = """có thể|mình ra|con suốt|tôi vẫn|nữa rồi|hôm nay|nhất định|được ạ|có lẽ|cơ thể|đau đầu|mệt mỏi|hình ảnh|tưởng tượng|thực tại|bữa tối|đồ ăn|đi mua|làm việc|ngày mai|cao trung|buổi sáng|tốt rồi|cảm ơn|xin lỗi|em xin|đúng vậy|mình sẽ|mình không|mẹ còn|mẹ có|mẹ nhờ|mẹ tin|nhờ con|mất rồi|bị mất|tìm lại|thấy sao|nhìn thấy|phòng y|y tế|cổng trường|tan học|tới trường|trường học|về nhà|về rồi|về trễ|trễ quá|quá nhỉ|bám theo|rốt cục|là cái|cái gì|được không|ngày trước|bắt đầu|tai họa|cà rốt|cà chua|trứng gà|chườm đá|quả nhiên|ngoài mình|hết rồi|cảm xúc|thể hiện|vui mừng|bó hoa|hoa này|đứa con|con ngoan|chút nữa|đến trường|xảy ra|chuyện gì|làm sao|bạn bè|lúc nào|không sao|tạm biệt|xin chào|vui vẻ|hạnh phúc|thời gian|cuộc sống|bình thường|thật sự|quan trọng|tại sao|mọi người|bây giờ|quay lại|tất cả|cẩn thận|thế nào|thế này|điều này|sức khỏe|rất nhiều|gặp lại|đi học|ngày hôm|chúng ta|ở đây|sẵn sàng|thành công|gia đình|điện thoại|đúng rồi|bạn có|như vậy|không biết|đầu tiên|trước khi|sau khi|lần nữa""".split(
    "|"
)


def repair(t):
    t = clean(t).replace("†", "t")
    t = re.sub(r"(?i)\bđươc a\b", "Được ạ", t)
    t = re.sub(r"(?i)\b(ngày) tước\b", r"\1 trước", t)
    t = re.sub(r"(?i)\b(bị) xỉủ\b", r"\1 xỉu", t)
    t = re.sub(r"(?i)\b(đã|được|nữa|xong) tồi\b", r"\1 rồi", t)
    t = re.sub(r"(?i)\b(thì|con|mình)\.([a-zà-ỹ])", r"\1 \2", t)
    t = re.sub(r"(?i)\b(đồ)-(ăn)\b", r"\1 \2", t)
    t = re.sub(r"(?i)\b(quá), (nhỉ)\b", r"\1 \2", t)
    t = t.replace(":.", "...")
    t = re.sub(r"(?i)\b(khô)ñ\b", r"\1ng", t)
    t = re.sub(r"(?i)\b(con)\. (đi)\b", r"\1 \2", t)
    t = re.sub(r"(?i)\b(gó) sao không\?", "Có sao không?", t)
    t = re.sub(r'^[„“"\'( ]+', "", t) if not re.search('[”")]', t[1:]) else t
    t = re.sub(r"\.{2,}", "...", t)
    t = re.sub(r"(?i)\b(\w{2,})[†⁄](\w+)\b", r"\1 \2", t)
    t = re.sub(r"(?i)\b(\w{2,})[ts](mình|xin)\b", r"\1 \2", t)
    parts = re.split(r"([^\W\d_]+)", t)
    for i in range(1, len(parts) - 2, 2):
        if parts[i + 1] != " ":
            continue
        a, b = parts[i].casefold(), parts[i + 2].casefold()
        if len(a) + len(b) < 3 or a + " " + b in PAIRS:
            continue
        for p in PAIRS:
            u, v = p.split()
            if a == u and b == v:
                break
            if a != u and b != v:
                continue
            j, old, new = (i, a, u) if b == v else (i + 2, b, v)
            if len(old) != len(new) or sum(x != y for x, y in zip(old, new)) > 1:
                continue
            if rank(old) > 0.35 and (old, new) not in {
                ("tồi", "rồi"),
                ("cói", "cái"),
                ("tước", "trước"),
                ("com", "con"),
                ("lợi", "lại"),
                ("thầy", "thấy"),
                ("mắt", "mất"),
                ("tôi", "tối"),
                ("rơ", "ra"),
                ("tê", "tế"),
                ("tượng", "tưởng"),
                ("tương", "tưởng"),
                ("tồi", "tôi"),
                ("nhí", "nhỉ"),
                ("bóm", "bám"),
                ("mơi", "mai"),
                ("nòy", "này"),
            }:
                continue
            if parts[j].isupper() or j > 1 and parts[j].istitle():
                continue
            parts[j] = new.capitalize() if parts[j][0].isupper() else new
            break
    return "".join(parts).strip()


def proposals(rows, job=None):
    groups = []
    for i, r in enumerate(rows):
        if job and i % 30 == 0:
            job.check()
            job.report(i / max(1, len(rows)), "Đang đối chiếu các câu liền nhau")
        t = r["text"]
        dur = r["end"] - r["start"]
        cluster = (
            i
            and abs(r["start"] - rows[i - 1]["end"]) < 0.06
            and groups
            and groups[-1][1] is None
        )
        if (
            (
                cluster
                and 0.24 < dur < 0.55
                and len("".join(words(t))) <= 3
                and bare(t).strip("!?., ")
                not in {
                    "u",
                    "a",
                    "da",
                    "oi",
                    "me",
                    "ba",
                    "di",
                    "co",
                    "ha",
                    "gi",
                    "em",
                    "anh",
                    "bo",
                    "im",
                    "um",
                }
            )
            or noise(t, dur, r["confidence"])
            or (
                dur < 0.95
                and len("".join(words(t))) <= 3
                and not re.search("[aeiouy]", bare(t))
                and not "".join(words(t)).isdigit()
            )
        ):
            groups.append(([r], None))
            continue
        if groups and groups[-1][1]:
            g, best = groups[-1]
            if (
                r["speaker"] == best["speaker"]
                and 0 <= r["start"] - g[-1]["start"]
                and r["start"] - g[-1]["end"] <= 0.26
                and (
                    similar(best["text"], t) or similar(repair(best["text"]), repair(t))
                )
            ):
                g.append(r)
                groups[-1] = (g, max(g, key=merit))
                continue
        groups.append(([r], r))
    out = []
    for g, best in groups:
        if best is None:
            out.append((g, None))
            continue
        t = repair(best["text"])
        if len(g) == 1 and t == best["text"]:
            out.append((g, best))
            continue
        out.append(
            (
                g,
                dict(
                    best,
                    start=g[0]["start"],
                    end=max(r["end"] for r in g),
                    text=t,
                    confidence=min(0.74, best["confidence"]),
                    status="ocr",
                ),
            )
        )
    return out
