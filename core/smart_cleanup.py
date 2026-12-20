"""Offline OCR cleanup and opt-in contextual suggestions. No per-film rules."""

import re
from collections import defaultdict, Counter
from difflib import SequenceMatcher
from .proof import rank, words, bare
from .subtitle_processor import clean

TOKEN = re.compile(r"[^\W_]+")
FIX = dict(
    zip(
        "phỏi quó nòy gậu thột nòo đôy ghuyện lhưng ngòy kñông cộu eậu".split(),
        "phải quá này cậu thật nào đây chuyện nhưng ngày không cậu cậu".split(),
        strict=True,
    )
)
PAIRS = [
    ("phòng y tê", "phòng y tế"),
    ("không sao roi", "không sao rồi"),
    ("gó thật", "có thật"),
    ("nhâm lẫn", "nhầm lẫn"),
    ("nhâm lỗn", "nhầm lẫn"),
    ("cơ the khỏe", "cơ thể khỏe"),
    ("cổng việc", "công việc"),
    ("không muôn", "không muốn"),
    ("là muôn giảm", "là muốn giảm"),
    ("chúng tq", "chúng ta"),
    ("thì rợ", "thì ra"),
    ("với mhgu", "với nhau"),
    ("khôngzềòn", "không còn"),
    ("nổi đau", "nỗi đau"),
    ("lù cho nỗi đau", "dù cho nỗi đau"),
    ("một tuan", "một tuần"),
    ("tôi tiền thêm", "tôi tiến thêm"),
    ("con ngữời", "con người"),
    ("đên trễ", "đến trễ"),
    ("cảm giớc", "cảm giác"),
    ("bữa tôi được", "bữa tối được"),
    ("mấy eon", "mấy con"),
    ("ẩn thê", "ẩn thế"),
    ("có thê", "có thể"),
    ("năng lựe", "năng lực"),
    ("xin lôi", "xin lỗi"),
    ("tôi xin lôi", "tôi xin lỗi"),
    ("vẫn chươ", "vẫn chưa"),
    ("giống nhou", "giống nhau"),
    ("gặp nhou", "gặp nhau"),
    ("cậu 1a", "cậu ta"),
    ("đồ ngôc", "đồ ngốc"),
    ("bôy giờ", "bây giờ"),
    ("cóm ơn", "cảm ơn"),
    ("mìm cười", "mỉm cười"),
    ("yếu đuổi", "yếu đuối"),
    ("tiền thêm một bước", "tiến thêm một bước"),
    ("hình ảnh tương tương", "hình ảnh tưởng tượng"),
    ("được nữa tồi", "được nữa rồi"),
    ("được tồi", "được rồi"),
    ("khổng sao", "không sao"),
    ("khổng phải", "không phải"),
    ("khổng được", "không được"),
    ("khổng thể", "không thể"),
    ("khổng có", "không có"),
    ("khổng biết", "không biết"),
    ("nối chia lìa", "nỗi chia lìa"),
    ("nổi lòng lưu luyến", "nỗi lòng lưu luyến"),
    ("nối lòng lưu luyến", "nỗi lòng lưu luyến"),
    ("chúng 1q", "chúng ta"),
    ("cậu 1q", "cậu ta"),
    ("anh 1a", "anh ta"),
    ("gho dù", "cho dù"),
    ("gho nên", "cho nên"),
    ("gho tới", "cho tới"),
    ("trồn nợ", "trốn nợ"),
    ("giỏi thoát", "giải thoát"),
    ("cô gắng", "cố gắng"),
    ("bắt đều", "bắt đầu"),
    ("bị bao vôy", "bị bao vây"),
    ("nguyên nhôn", "nguyên nhân"),
    ("hồigphục", "hồi phục"),
    ("khổng muôn", "không muốn"),
    ("cô gói đó", "cô gái đó"),
    ("có thật lò", "có thật là"),
    ("không có vân đề", "không có vấn đề"),
    ("không nhìn thầy nó", "không nhìn thấy nó"),
    ("giấu kín nổi lòng", "giấu kín nỗi lòng"),
    ("chúng tơ có", "chúng ta có"),
    ("có thể nhìn thầy yêu quái", "có thể nhìn thấy yêu quái"),
    ("mình có thê", "mình có thể"),
]
PHRASES = [(re.compile(r"\b" + re.escape(a) + r"\b", re.I), b) for a, b in PAIRS]
SHORT = set("ừ ừm à ạ ô ồ ê hả dạ ơi đi ừh ờ mẹ bố ba má có ta ai em ơ ủa ha".split())
NEG = set("không chưa chả chẳng đừng chớ never no not without".split())
NUM = set("một hai ba bốn năm sáu bảy tám chín mười trăm nghìn ngàn triệu tỷ".split())
VI = set(
    "tôi ta mình không có cậu đang người làm đã nhưng rồi sao phải vậy cũng nói chứ đâu điều được biết đến anh".split()
)


def cap(old, new):
    if old.isupper():
        return new.upper()
    return new[0].upper() + new[1:] if old[0].isupper() else new


def fix_vi(t, merge):
    t = TOKEN.sub(
        lambda m: cap(m[0], FIX[m[0].casefold()]) if m[0].casefold() in FIX else m[0], t
    )
    if "://" not in t and not re.search(r"\d[/\\*]", t):
        t = re.sub(r"(?<=[^\W\d_])[*\\/](?=[^\W\d_])", " ", t)
    # Resolving one corrupted word can expose an earlier phrase rule.
    for _ in range(2):
        before = t
        for pattern, new in PHRASES:
            t = pattern.sub(lambda m: cap(m[0], new), t)
        if t == before:
            break
    t = re.sub(r"^[¡\x60'|]+\s*(?=[^\W\d_])", "", t)
    t = re.sub(r"\s*[|\x60£_]+$", "", t)
    t = re.sub(r"(?<=\w)\s*:$", "", t)
    if t.casefold() == "vông":
        t = cap(t, "vâng")
    if merge and re.fullmatch(r"([\w ,]{14,}) \1", t, re.I) and len(words(t)) >= 8:
        t = t[: len(t) // 2]
    return clean(t)


def debris(t):
    w = words(t)
    if not w or re.search(r"\d[.,]\d|\d+%|\d+:\d+", t):
        return False
    if len(t) > 36 or max(map(len, w)) > 6:
        return False
    odd = sum(not c.isalnum() and not c.isspace() and c not in ".,?!-:…" for c in t)
    mixed = sum(any(c.isdigit() for c in x) and not x.isdecimal() for x in w)
    isolated = sum(len(x) == 1 for x in w)
    good = sum(len(x) > 1 and x.isalpha() and rank(x) > 0.68 for x in w)
    if good >= 2 or any(len(x) >= 4 and x.isalpha() for x in w):
        return False
    if good == 1 and not (len(w) >= 4 and isolated >= 2):
        return False
    return bool(
        (odd >= 2 and (mixed or isolated or len(w) >= 3))
        or (mixed and odd and len(w) >= 2)
        or (
            len(w) >= 4
            and isolated >= 2
            and (mixed or odd or any(c.isdigit() for c in t))
        )
        or (len(w) >= 3 and isolated >= 2 and odd and not good)
    )


def values(t):
    return re.findall(r"(?<!\w)\d+(?:[.,:/]\d+)*%?(?!\w)|\b[A-Za-z]+\d+\b", t)


def conflict(a, b):
    x, y = words(a), words(b)
    for protected in (NEG, NUM):
        if [w for w in x if w in protected] != [w for w in y if w in protected]:
            return True
    return values(a) != values(b)


def broken(t):
    return bool(
        re.search(
            r"[ñöŸ€§†‡¬#@]|\b(?:\d+[^\W\d_]|[^\W\d_]+\d+[^\W\d_])|[a-z][A-Z]{2}", t
        )
    )


def prepare(rows, merge):
    vi = sum(
        x in VI or x in FIX or x in SHORT for r in rows for x in words(r["text"])
    ) >= min(5, len(rows)) or any(
        re.search("[ạảấầẩẫậắằẳẵặẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹđ]", r["text"], re.I)
        for r in rows
    )
    work = []
    reason = {}
    for i, r in enumerate(rows):
        t = r["text"]
        if vi and not re.search(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", t):
            if re.fullmatch(
                r"(?i)(?:https?://|www\.|bit\.ly/|tinyurl\.com/|t\.me/)\S+", t.strip()
            ):
                reason[i] = "Dòng chỉ có liên kết"
                t = ""
            elif debris(t):
                reason[i] = "Nhiễu OCR • ký tự rời hoặc mã hỏng"
                t = ""
            else:
                t = fix_vi(t, merge)
                if t != r["text"]:
                    reason[i] = "Sửa OCR theo từ và ngữ cảnh"
        work.append(r if t == r["text"] else dict(r, text=t, status="ocr"))
    if vi:
        for i in range(1, len(rows) - 1):
            trio = rows[i - 1 : i + 2]
            if (
                all(re.fullmatch(r"[a-z][A-Z][a-zA-Z]{7,}", x["text"]) for x in trio)
                and len({x["text"][:5] for x in trio}) == 1
                and trio[-1]["start"] - trio[0]["start"] <= 10
            ):
                for k in (i - 1, i, i + 1):
                    work[k] = dict(work[k], text="")
                    reason[k] = (
                        "Ba chuỗi ký tự không có khoảng trắng, cùng tiền tố hỏng"
                    )

        # Require a run, not a single unfamiliar word. Keep readable speech and names.
        def fragment(t):
            w = words(t)
            if (
                not w
                or re.search(r"\d+%|\d+[:.,]\d+", t)
                or any(x in SHORT or x in VI for x in w)
            ):
                return False
            if not 2 <= len(w) <= 8 or any(
                len(x) >= 4 and x.isalpha() and not re.search(r"[a-z][A-Z]", m[0])
                for x, m in zip(w, TOKEN.finditer(t))
            ):
                return False
            return (
                max(map(len, w)) <= 3
                or broken(t)
                or re.search(r"[a-z][A-Z]|\(\d{3}", t)
            ) and bool(re.search(r"[0-9#§‡]|[A-Z]{2}", t))

        run = []
        for i in range(len(rows) + 1):
            ok = i < len(rows) and fragment(rows[i]["text"])
            if not ok or (
                run
                and (
                    rows[i]["start"] - rows[run[-1]]["end"] > 6
                    or rows[i]["speaker"] != rows[run[-1]]["speaker"]
                )
            ):
                if (
                    len(run) >= 4
                    and sum(
                        bool(re.search(r"[#§‡]|[a-z][A-Z]", rows[k]["text"]))
                        for k in run
                    )
                    >= 2
                ):
                    for k in run:
                        work[k] = dict(rows[k], text="")
                        reason[k] = "Chuỗi OCR hỏng liên tiếp"
                run = []
            if ok:
                run.append(i)
        for i in range(2, len(rows)):
            t = work[i]["text"]
            if not merge or not re.match(r"^(?:Tập|Episode)\s+\d+\s*[:–-]", t, re.I):
                continue
            if all(
                work[k]["text"].endswith(" " + t)
                and work[k]["speaker"] == work[i]["speaker"]
                and 0 <= work[i]["start"] - work[k]["start"] <= 8
                for k in (i - 1, i - 2)
            ):
                for k in (i - 2, i - 1):
                    prefix = work[k]["text"][: -len(t)].strip()
                    if len(words(prefix)) >= 2:
                        work[k] = dict(work[k], text=prefix, status="ocr")
                        reason[k] = "Bỏ tiêu đề bám cuối câu, giữ dòng tiêu đề riêng"
    if vi and merge:
        for i in range(1, len(rows)):
            previous = work[i - 1]
            current = work[i]
            if (
                previous["speaker"] != current["speaker"]
                or not 0 <= current["start"] - previous["end"] <= 1
            ):
                continue
            if len(words(previous["text"])) >= 4 and re.fullmatch(
                r"\d[A-Z] " + re.escape(previous["text"]), current["text"]
            ):
                work[i] = dict(current, text=previous["text"], status="ocr")
                reason[i] = "Tiền tố nhiễu trước câu lặp"
    if merge:
        for i in range(1, len(rows) - 1):
            left, mid, right = work[i - 1 : i + 2]
            if len({r["speaker"] for r in (left, mid, right)}) != 1:
                continue
            if not (
                0 <= mid["start"] - left["end"] <= 1.5
                and 0 <= right["start"] - mid["end"] <= 1.5
            ):
                continue
            a, b, c = [words(r["text"]) for r in (left, mid, right)]
            if min(len(a), len(c)) >= 2 and a != c and b in (a + c, c + a):
                work[i] = dict(mid, text="")
                reason[i] = "Dòng giữa chép lại nguyên hai câu liền kề"
    return work, reason


def review(rows):
    # User review only: never use these guesses in automated exports.
    from .finishing import likeness, clarity

    names = Counter(
        token
        for r in rows
        for token in TOKEN.findall(r["text"])
        if token.istitle()
        and len(token) >= 5
        and token.isalpha()
        and rank(token.lower()) < 0.3
    )
    common = defaultdict(list)
    for name, n in names.most_common():
        if n >= 20:
            common[name[0], len(name)].append(name)
    variants = {}
    for name, n in names.items():
        choices = [
            candidate
            for candidate in common[name[0], len(name)]
            if names[candidate] >= 1.3 * n
            and sum(a != b for a, b in zip(name, candidate)) == 1
        ]
        if len(choices) == 1:
            variants[name] = choices[0]
    contexts = defaultdict(Counter)
    for r in rows:
        w = words(r["text"])
        for a, b, c in zip(w, w[1:], w[2:]):
            contexts[a, c][b] += 1
    out = []
    i = 0
    while i < len(rows):
        r = rows[i]
        t = r["text"]
        w = words(t)
        if i + 1 < len(rows):
            s = rows[i + 1]
            u = s["text"]
            if (
                r["speaker"] == s["speaker"]
                and 0 <= s["start"] - r["start"] <= 5
                and min(len(w), len(words(u))) >= 2
            ):
                score = likeness(t, u)
                if (
                    score >= 0.70
                    and not conflict(t, u)
                    and re.findall(r"\d+", t) == re.findall(r"\d+", u)
                ):
                    best = max((r, s), key=lambda x: clarity(x, x["text"]))
                    new = dict(
                        r,
                        text=best["text"],
                        end=max(r["end"], s["end"]),
                        uncertain=True,
                        why=f"Gần giống {score:.0%} • đối chiếu trước khi gộp",
                    )
                    new.pop("anchor", None)
                    new.pop("pace", None)
                    if not r.get("bo_locked") and not s.get("bo_locked"):
                        out.append(([r, s], new))
                        i += 2
                        continue
        why = ""
        proposal = t
        tokens = list(TOKEN.finditer(t))
        for token in tokens:
            if token[0] in variants:
                alt = variants[token[0]]
                proposal = t[: token.start()] + alt + t[token.end() :]
                why = f"Tên riêng • {token[0]} ({names[token[0]]}) / {alt} ({names[alt]}) • cần đối chiếu"
                break
        if not why and len(tokens) == len(w):
            for k in range(1, len(w) - 1):
                votes = contexts[w[k - 1], w[k + 1]]
                guess, n = votes.most_common(1)[0]
                if (
                    guess != w[k]
                    and n >= 3
                    and n >= 3 * votes[w[k]]
                    and guess.isalpha()
                    and w[k].isalpha()
                    and rank(guess) > 0.7
                    and tokens[k][0].islower()
                    and not ({guess, w[k]} & (NEG | NUM))
                    and SequenceMatcher(None, bare(guess), bare(w[k])).ratio() >= 0.65
                ):
                    proposal = t[: tokens[k].start()] + guess + t[tokens[k].end() :]
                    why = f"Ngữ cảnh trong tệp • {n} lần dùng “{guess}”"
                    break
        if not why and (
            broken(t) or re.search(r"[a-z][A-Z][a-z]+[A-Z]|[\[\]{}]|[A-Z][a-z][A-Z]", t)
        ):
            why = "Ký tự hoặc chữ số lẫn trong từ"
        if not why and re.search(r"\b(?:tập|episode)\s*\d+\s*[:–-]", t, re.I):
            why = "Tiêu đề có thể lẫn với lời thoại"
        if not why and re.search(r"\b(\w+(?: \w+){1,}) \1\b", t, re.I):
            why = "Cụm từ lặp • có thể là lời nói tự nhiên"
        if (
            not why
            and len(w) >= 3
            and sum(x.isalpha() and rank(x) > 0.65 for x in w) == 0
            and any(len(x) < 2 for x in w)
        ):
            why = "Có thể là nhiễu hoặc tên riêng"
        out.append(([r], dict(r, text=proposal, uncertain=True, why=why) if why else r))
        i += 1
    return out
