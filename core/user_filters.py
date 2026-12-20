"""Two per-user, editable UTF-8 lists. Match literal text, never regex."""

import unicodedata
from config.settings import DATA
from .subtitle_manager import atomic

DIRECTORY = DATA / "BoLoc"
FILES = ("lọc_chính_xác.txt", "lọc_tích_cực.txt")
DEFAULTS = (
    "1#\nL Ì\n2051! HHÿ — mm\n",
    "bit.ly/\nbit.ly /\nbi†.ly/\nbi†.ly /\nbii.ty/\nanimevietsubtv\n",
)


def paths():
    try:
        DIRECTORY.mkdir(exist_ok=True, parents=True)
        files = [DIRECTORY / name for name in FILES]
        for path, sample in zip(files, DEFAULTS):
            if not path.exists():
                try:
                    with path.open("x", encoding="utf-8-sig") as f:
                        f.write(sample)
                except FileExistsError:
                    pass
        return files
    except OSError as e:
        raise ValueError("Không tạo được tệp lọc trong " + str(DIRECTORY)) from e


def load(path):
    try:
        data = path.read_bytes()
        return data.decode(
            "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        )
    except UnicodeError as e:
        raise ValueError("Hãy lưu " + path.name + " ở định dạng UTF-8.") from e
    except OSError as e:
        raise ValueError("Không đọc được " + str(path)) from e


def save(path, text):
    try:
        atomic(path, text)
    except OSError as e:
        raise ValueError("Không ghi được " + str(path)) from e


def norm(s):
    return unicodedata.normalize("NFC", s.strip())


def matches(rows, mode):
    raw = load(paths()[mode])
    rules = {norm(line) for line in raw.splitlines() if line.strip()}
    if not rules:
        raise ValueError(
            "Danh sách trống. Chọn Sửa tệp lọc để thêm chuỗi vào " + FILES[mode]
        )
    if not mode:
        return [i for i, r in enumerate(rows) if norm(r["text"]) in rules]
    # Index candidate substrings by first character so a long list stays responsive.
    tree = {}
    for rule in rules:
        node = tree
        for c in rule.casefold():
            node = node.setdefault(c, {})
        node[None] = True

    def contains(text):
        for i, c in enumerate(text):
            node = tree.get(c)
            if node is None:
                continue
            while node is not None:
                if None in node:
                    return True
                i += 1
                if i == len(text):
                    break
                node = node.get(text[i])
        return False

    return [i for i, r in enumerate(rows) if contains(norm(r["text"]).casefold())]
