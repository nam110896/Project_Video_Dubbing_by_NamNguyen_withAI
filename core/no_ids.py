"""Use timestamps when supplied, else require unambiguous line alignment."""

import re
from .subtitle_manager import seconds
from .subtitle_processor import cue
from .lab import TIME


def index_rows(rows):
    last = -1
    for i, r in enumerate(rows, 1):
        n = r.get("id")
        if type(n) != int or n <= last:
            if type(n) == int:
                r.setdefault("source_ids", [n])
            n = max(i, last + 1)
        r["id"] = last = n
    return rows


def update(text, old):
    lines = [x.strip() for x in text.lstrip("\ufeff").splitlines() if x.strip()]
    if not lines:
        raise ValueError("Chưa có lời thoại.")
    if "-->" not in text:
        if not old or len(lines) != len(old):
            raise ValueError(
                f"Có {len(lines)} câu và {len(old)} mốc. Cần một câu mỗi mốc hoặc nhập kèm thời gian. Bảng cũ được giữ nguyên."
            )
        result = []
        for r, s in zip(old, lines):
            s = re.sub(r"^\d+\s*[|\t]\s*", "", s)
            s = re.sub(r"^\[Vai [ABC]\]\s*", "", s)
            if not s:
                raise ValueError("Lời thoại trống.")
            result.append(dict(r, text=s, status="ocr"))
        return index_rows(result)
    lookup = {}
    for i, r in enumerate(old):
        k = (round(r["start"], 3), round(r["end"], 3))
        lookup.setdefault(k, []).append(i)
    new = []
    seen = set()
    for line in lines:
        m = re.fullmatch(
            r"(?:\d+\s*\|\s*)?"
            + TIME
            + r"\s*\|?\s*(?:(?:\[Vai ([ABC])\]|Vai ([ABC])\s*\|)\s*)?(.+)",
            line,
        )
        if not m:
            raise ValueError(
                "Nhập mỗi dòng theo mẫu thời gian bắt đầu --> kết thúc | lời thoại."
            )
        a, b = seconds(m[1]), seconds(m[2])
        if (a, b) in seen:
            raise ValueError("Hai dòng cùng mốc. Hãy kiểm tra lại.")
        seen.add((a, b))
        if old:
            idx = lookup.get((a, b), [])
            if len(idx) != 1:
                raise ValueError(
                    "Không xác định được mốc duy nhất. Bảng cũ được giữ nguyên."
                )
            i = idx[0]
            if not new:
                new = [dict(x) for x in old]
            new[i].update(text=m[5], status="ocr")
        else:
            new.append(cue(a, b, m[5], speaker=m[3] or m[4] or "A"))
    return index_rows(new)
