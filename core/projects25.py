"""Readable local project folders. Old film-key directories migrate on first open."""
import json
from pathlib import Path
from config.settings import digest
from .export_names import safe_name
from .subtitle_manager import atomic
from .portable16 import linked


def directory(root):
    p = Path(root) / "Projects"
    if linked(p):
        raise ValueError("Projects là liên kết. Hãy chọn thư mục dữ liệu của app.")
    p.mkdir(parents=True, exist_ok=True)
    return p


def old_home(root, v):
    return Path(root) / "Films" / digest([v["path"], v["key"]])[:24]


def metadata(home):
    if linked(home) or linked(home / "project.json"):
        raise ValueError("Thư mục dự án chứa liên kết.")
    d = json.loads((home / "project.json").read_text("utf8"))
    v = d["video"]
    if not isinstance(v["path"], str) or not isinstance(v["key"], str):
        raise ValueError("Dữ liệu video không hợp lệ.")
    return v


def local_ref(root, path):
    """Recognize only app-owned local project folders (or their project.json)."""
    p = Path(path)
    if p.name == "project.json" and p.is_file():
        p = p.parent
    if p.parent.resolve() not in ((Path(root)/"Projects").resolve(),
                                  (Path(root)/"Films").resolve()):
        return None
    if not p.is_dir() or not (p/"project.json").is_file():
        return None
    return p, metadata(p)


def entries(root):
    for parent in (directory(root), Path(root) / "Films"):
        if linked(parent):
            continue
        for p in parent.glob("*/project.json"):
            try:
                v = metadata(p.parent)
                yield p.parent, v, p.stat().st_mtime_ns
            except (OSError, ValueError, KeyError, TypeError):
                continue


def same(v, other):
    return v["key"] == other["key"] and v["path"] == other["path"]


def local_home(root, v, requested=None):
    base = directory(root)
    old = old_home(root, v)
    if requested is not None and requested.parent.resolve() == base.resolve():
        if not same(v, metadata(requested)):
            raise ValueError("Video nguồn đã thay đổi. Dữ liệu dự án được giữ nguyên.")
        return requested
    for p, other, _ in entries(root):
        if p.parent == base and same(v, other):
            return p
    stem = "project-" + safe_name(Path(v["path"]).stem)[:52].rstrip(" .")
    n = 1
    # Names are case-insensitively unique, as on Windows.
    existing = {p.name.casefold() for p in base.iterdir()}
    while True:
        dest = base / (stem if n == 1 else f"{stem} ({n})")
        if dest.name.casefold() not in existing:
            break
        n += 1
    if old.exists() or linked(old):
        if linked(old) or linked(old.parent):
            raise ValueError("Thư mục dữ liệu cũ là liên kết.")
        if (old / "project.json").exists() and not same(v, metadata(old)):
            raise ValueError("Dữ liệu cũ không khớp video. Chưa di chuyển dự án.")
        # Both folders are inside Studio21. Rename preserves all checkpoints
        # including databases and large intermediate files without duplicating them.
        if Path(v["path"]).resolve().is_relative_to(old.resolve()):
            raise ValueError("Video nguồn nằm trong thư mục dữ liệu cũ. Chưa di chuyển dự án.")
        old.rename(dest)
    else:
        dest.mkdir()
    # Also makes an empty/new project discoverable before the first autosave.
    if not (dest/"project.json").exists():
        atomic(dest/"project.json", json.dumps({"video": v}, ensure_ascii=False))
    return dest
