"""One editable dictionary, plus legacy per-project entries."""
import re
from functools import lru_cache
from config.settings import DATA
from core.subtitle_processor import clean
from core.subtitle_manager import atomic

ROOT = DATA / "Studio21" / "Dictionary"
DEFAULT = "# AI = ây ai\n# Welcome = queo com\n# USD = đô la Mỹ\n"


def file():
    return ROOT / "pronunciation.txt"


def read():
    p = file()
    if not p.exists():
        atomic(p, DEFAULT)
    return p.read_text("utf-8-sig")


def parse(text, strict=True):
    result = {}
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k, _, v = line.partition("=")
        k, v = clean(k), clean(v)
        if not k.removeprefix("(?i)").strip() or not v or (strict and k in result):
            raise ValueError(f"Dòng {i} trùng hoặc sai định dạng • AI = ây ai")
        result[k] = v
    if strict:
        folded = [k[4:].casefold() for k in result if k.startswith("(?i)")]
        if len(set(folded)) != len(folded) or set(folded).intersection(k.casefold() for k in result):
            raise ValueError("Trùng từ khi bỏ phân biệt hoa thường.")
    return result


def save(text, original):
    parse(text)
    current = read()
    if current != original:
        raise ValueError("Từ điển đã đổi bên ngoài. Mở lại để tránh ghi đè.")
    if current != text:
        try:
            parse(current)
        except ValueError:
            atomic(ROOT / "invalid.txt", current)
        else:
            atomic(ROOT / "pronunciation.bak", current)
        atomic(file(), text)
        load.cache_clear()


@lru_cache(8)
def load(path, stamp, size):
    return path.read_text("utf-8-sig")


def current():
    p = file()
    try:
        st = p.stat()
    except FileNotFoundError:
        return DEFAULT
    return load(p, st.st_mtime_ns, st.st_size)


@lru_cache(12)
def compile_rules(raw, overrides):
    mapping = parse(overrides, False)
    mapping.update(parse(raw))
    keys = sorted(mapping, key=lambda x: -len(x.removeprefix("(?i)")))
    exact = {k: mapping[k] for k in keys if not k.startswith("(?i)")}
    folded = {k[4:].casefold(): mapping[k] for k in keys if k.startswith("(?i)")}
    parts = ["(?i:" + re.escape(k[4:]) + ")" if k.startswith("(?i)") else re.escape(k) for k in keys]
    pattern = re.compile(r"(?<!\w)(?:" + "|".join(parts or ["(?!)"]) + r")(?!\w)")
    return pattern, lambda m: exact.get(m[0], folded.get(m[0].casefold(), m[0]))


def rules(overrides=""):
    return compile_rules(current(), overrides)


def prepare(text, overrides):
    pattern, replace = rules(overrides)
    return pattern.sub(replace, clean(text))


def spoken_rows(rows, settings):
    """Route only matching English spans to Vietnamese. Keep original table unchanged."""
    pattern, _ = rules(settings.get("dict", ""))
    out = []
    for index,r in enumerate(rows,1):
        if r.get("lang") != "en":
            out.append(r)
            continue
        fallback = settings.get("english") == FALLBACK
        if settings.get("native_en") and not fallback:
            out.append(r)
            continue
        def unmatched(text):
            item = dict(r,text=text)
            if fallback:item.update(lang="vi",unknown_en=index)
            return item
        s = r["text"]
        pos = 0
        for match in pattern.finditer(s):
            start, end = match.span()
            while end < len(s) and s[end] in '.,;!?…”"':
                end += 1
            if s[pos:start].strip():
                out.append(dict(unmatched(s[pos:start].strip()),pause="chunk"))
            out.append(dict(r, text=s[start:end], lang="vi", pause="chunk"))
            pos = end
        if not pos:
            out.append(unmatched(s))
        elif s[pos:].strip():
            out.append(unmatched(s[pos:].strip()))
        else:
            out[-1]["pause"] = r["pause"]
    return out


FALLBACK = "Đọc tiếng Anh bằng giọng Việt"


def detect(text, legacy=""):
    from collections import Counter
    pattern, _ = rules(legacy)
    text = re.sub(r"https?://\S+|\S+@\S+", " ", text)
    words = re.findall(r"\b[A-Za-z]{2,32}\b", pattern.sub(" ", text))
    return [w for w, _ in Counter(w for w in words if w.isupper() or len(w) >= 4).most_common(100)]


def pending(text="", legacy="", extra=()):
    p = ROOT / "suggestions.txt"
    old = p.read_text("utf-8-sig").splitlines() if p.exists() else []
    pattern, _ = rules(legacy)
    words = list(dict.fromkeys(w for w in list(extra) + old + detect(text, legacy)
                               if re.fullmatch("[a-zA-Z0-9’\x27-]{1,48}", w) and not pattern.fullmatch(w)))[:500]
    atomic(p, "".join(w+"\n" for w in words))
    return words


def suggest(words, job):
    from core import builtin_qwen as q
    if not q.ready():
        raise ValueError("Cần cài Qwen3 cục bộ. Bạn vẫn có thể nhập cách đọc thủ công.")
    keys = words[:24]
    schema = dict(type="object", properties={k:dict(type="string") for k in keys},
                  required=keys, additionalProperties=False)
    messages = [dict(role="user", content="Phiên âm theo cách đọc tiếng Việt, ví dụ AI = ây ai. Chỉ trả JSON cho các từ " + ", ".join(keys))]
    with q.engine(q.NAME, job):
        data = q.infer(messages, schema, job)
    if not data:
        raise ValueError("Qwen chưa trả về đề xuất hợp lệ.")
    return {k:clean(data[k]) for k in keys if 0 < len(clean(data[k])) <= 100 and "=" not in data[k]}


def lookup(text, legacy=""):
    pattern, replace = rules(legacy)
    missing = re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*",pattern.sub(" ",text))
    missing = [w for w in missing if not w.isdigit()]
    return pattern.sub(replace,text), list(dict.fromkeys(missing))


def export_table(path, cells, legacy="", suggestions=True):
    lines=["STT\tĐoạn đọc\tSố chữ\tNgắt\tVI / EN\tCách đọc"]
    unknown={}
    for row in cells:
        fields=[s.replace("\t"," ").replace("\r"," ").replace("\n"," ") for s in row]
        note=""
        if fields[4].strip().upper() in ("EN","AUTO","VI + EN"):
            from core.reader28 import language_parts
            english=fields[1] if fields[4].strip().upper()=="EN" else " ".join(t for lang,t in language_parts(fields[1]) if lang=="en")
            readout, missing=lookup(english,legacy)
            note="Unknow" if missing else readout
            if missing and rules(legacy)[0].search(fields[1]):
                note+=" • "+", ".join(missing)
            for word in missing:unknown[word]=None
        lines.append("\t".join(fields+[note]))
    atomic(path,"\n".join(lines)+"\n")
    if suggestions and unknown:
        for n in range(1,10000):
            p=path.with_name(path.stem+"_Unknow"+(f"_{n}" if n>1 else "")+".txt")
            try:
                with p.open("x",encoding="utf8") as f:
                    f.write("# Điền cách đọc sau dấu = rồi nhập TXT vào từ điển.\n")
                    f.writelines(w+" = \n" for w in unknown)
                return p
            except FileExistsError:continue
        raise ValueError("Chọn tên tệp khác để lưu các từ chưa có cách đọc.")
