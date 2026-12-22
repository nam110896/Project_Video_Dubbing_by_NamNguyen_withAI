"""UTF-8 film transcripts. Bind OCR metadata to the exact saved text."""
import hashlib
import json
import time
from .export_names import film_from_path
from .subtitle_manager import atomic, read_txt, stamp


def target(home, project):
    name = project.get("transcript", "")
    if not name.endswith("_transcript.txt"):
        name = film_from_path(project["video"]["path"])[:150] + "_transcript.txt"
    if any(c in name for c in "/\\:") or (home / name).is_symlink():
        raise ValueError("Đường dẫn bảng thoại không hợp lệ.")
    return home / name


def load_rows(home, project):
    if not project.get("transcript", "").endswith("_transcript.txt"):
        old = home / "transcript.json"
        return json.loads(old.read_text("utf8"))["rows"]
    path = target(home, project)
    data = path.read_bytes()
    rows = read_txt(path) if data.strip() else []
    meta = project.get("ocr_metadata", [])
    if hashlib.sha256(data).hexdigest() == project.get("text_sha256") and len(meta) == len(rows):
        for r, extra in zip(rows, meta):
            r.update(extra)
    else:
        # A hand-edited file has no reliable approval or voice anchors.
        for r in rows:
            r.update(status="ocr", confidence=0.0)
    return rows


def save_rows(home, project, rows):
    path = target(home, project)
    text = "".join(f"{r.get('id',i)}\n{stamp(r['start'])} --> {stamp(r['end'])}\n[Vai {r['speaker']}] {r['text']}\n\n"
                   for i,r in enumerate(rows,1))
    meta = [{k:v for k,v in r.items() if k not in ("start","end","text","id","speaker")
             and not (k=="original" and v==r["text"])} for r in rows]
    info = dict(transcript=path.name, ocr_metadata=meta,
                text_sha256=hashlib.sha256(text.encode()).hexdigest())
    if path.exists() and project.get("transcript") != path.name:
        raise ValueError(f"Tệp trùng tên đã tồn tại • {path.name}")
    if path.exists() and (project.get("ocr_metadata") != meta or path.read_bytes()!=text.encode()):
        old = load_rows(home,project)
        atomic(home/"History"/(str(time.time_ns())+".json"),json.dumps(dict(rows=old),ensure_ascii=False))
    if not path.exists() or path.read_bytes()!=text.encode():
        atomic(path,text)
    return info
