import re, json, os, tempfile
from pathlib import Path
from .subtitle_processor import cue, clean


def stamp(t):
    secs, ms = divmod(round(t * 1000), 1000)
    return f"{secs // 3600:02}:{secs // 60 % 60:02}:{secs % 60:02},{ms:03}"


def seconds(s):
    m = re.fullmatch(r"(\d+):([0-5]\d):([0-5]\d)(?:[,.](\d{1,3}))?", s.strip())
    if not m:
        raise ValueError("Thời gian cần có dạng 00:01:05,000")
    return (
        int(m[1]) * 3600
        + int(m[2]) * 60
        + int(m[3])
        + int((m[4] or "0").ljust(3, "0")) / 1000
    )


def validate(rows, duration, threshold=None):
    if not rows:
        raise ValueError("Chưa có phụ đề.")
    for i, r in enumerate(rows, 1):
        if (
            not clean(r["text"])
            or not 0 <= r["start"] < r["end"]
            or (
                (
                    r["start"] >= duration
                    or (r["end"] > duration + 0.001 and i != len(rows))
                )
                and not (
                    r.get("anchor") and 0 <= r["anchor"][0] < duration and r.get("pace")
                )
            )
        ):
            raise ValueError(f"Kiểm tra nội dung và thời gian dòng {i}.")
        if (
            threshold is not None
            and r["confidence"] < threshold
            and r["status"] != "approved"
        ):
            raise ValueError(f"Cần duyệt dòng {i} trước khi tạo giọng.")


def atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf8", newline="", dir=path.parent, delete=False
    ) as f:
        temp = f.name
    try:
        with open(temp, "w", encoding="utf8", newline="") as f:
            f.write(text)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def save(path, rows, **meta):
    atomic(
        path,
        json.dumps(
            dict(
                **meta, rows=[dict(r, id=r.get("id", i)) for i, r in enumerate(rows, 1)]
            ),
            ensure_ascii=False,
            indent=2,
        ),
    )


def srt(path, rows, *, sequential=False):
    atomic(
        path,
        "".join(
            f"{i if sequential else r.get('id', i)}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}\n\n"
            for i, r in enumerate(rows, 1)
        ),
    )


def read_srt(path):
    return parse_blocks(Path(path).read_text("utf-8-sig"))


def parse_blocks(text, *, strict=False):
    rows = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        n = len(rows) + 1
        if lines and lines[0].isdigit():
            n = int(lines.pop(0))
        if rows and n <= rows[-1]["id"]:
            n=rows[-1]["id"]+1
        if len(lines) < 2 or (strict and any('-->' in line for line in lines[1:])):
            raise ValueError(f"Đoạn {len(rows)+1} cần mốc và lời thoại. Cách các đoạn bằng dòng trống.")
        try:
            a, b = map(seconds, lines[0].split("-->"))
        except ValueError as exc:
            raise ValueError(f"Đoạn {len(rows)+1} sai mốc. Ví dụ 00:00:01,000 --> 00:00:03,000") from exc
        rows.append(
            dict(
                cue(a, b, clean(" ".join(lines[1:])), approved=True),
                id=n,
            )
        )
    return rows


def transcript_txt(path, rows):
    atomic(
        path,
        "".join(
            f"{r.get('id', i)}\n{stamp(r['start'])} --> {stamp(r['end'])}\n[Vai {r['speaker']}] {r['text']}\n\n"
            for i, r in enumerate(rows, 1)
        ),
    )


def read_txt(path):
    try:
        rows = read_srt(path)
    except ValueError as exc:
        raise ValueError(
            "TXT cần mã UTF-8 và mốc thời gian như 00:00:01,000 --> 00:00:03,500. Mỗi câu cách nhau một dòng trống."
        ) from exc
    return extract_roles(rows)


def extract_roles(rows):
    for i, r in enumerate(rows, 1):
        match = re.match(r"^\[Vai ([ABC])\]\s*", r["text"])
        if match:
            r["speaker"] = match[1]
            r["text"] = r["original"] = r["text"][match.end() :]
        elif r["text"].startswith("[Vai "):
            raise ValueError(f"Kiểm tra vai ở dòng {i}. Chọn A, B hoặc C.")
    return rows
