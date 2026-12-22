"""Folder projects: portable relative references, verified video, transactional conversion."""

from pathlib import Path, PurePosixPath
import hashlib, json, os, re, shutil, tempfile
from config.settings import digest
from .subtitle_manager import atomic
from .export_names import safe_name

MANIFEST = "VideoDubber.project.json"
FORMAT = "VideoDubberPro/1"
STATE = "State"
SOURCE = "Media"
OUTPUT = "Output"
VOICES = "Voices"
PENDING = re.compile(r"(?:voice_pending|pending_[a-f0-9]{32})\.json")
WAV = re.compile(r"[a-f0-9]{64}(?:\.(?:pace|fit))?\.wav")


def read(path):
    data = json.loads(path.read_text("utf8"))
    if not isinstance(data, dict):
        raise ValueError("Dữ liệu dự án không hợp lệ.")
    return data


def write(path, d):
    atomic(path, json.dumps(d, ensure_ascii=False))


def linked(p):
    return p.is_symlink() or getattr(p, "is_junction", lambda: False)()


def inside(root, name, folders=(SOURCE, OUTPUT)):
    if not isinstance(name, str) or any(x in name for x in ("\\", ":", "\0")):
        raise ValueError("Đường dẫn trong dự án không hợp lệ.")
    parts = PurePosixPath(name).parts
    if (
        len(parts) < 2
        or parts[0] not in folders
        or ".." in parts
        or any(s != safe_name(s) for s in parts)
    ):
        raise ValueError("Đường dẫn không thuộc thư mục dự án.")
    p = root.joinpath(*parts)
    if not p.resolve().is_relative_to(root.resolve()):
        raise ValueError("Liên kết bên ngoài dự án.")
    return p


def folder_of(path):
    p = Path(path)
    if p.is_dir():
        return p if (p / MANIFEST).is_file() else None
    if p.name == MANIFEST:
        return p.parent
    if p.parent.name in (SOURCE, STATE) and (p.parent.parent / MANIFEST).is_file():
        root = p.parent.parent
        if (
            p.name == "project.json"
            or read(root / MANIFEST).get("source") == p.relative_to(root).as_posix()
        ):
            return root
    return None


def transfer(src, dst, j, title, hashing=False):
    size = src.stat().st_size
    done = 0
    h = hashlib.sha256() if hashing else None
    with src.open("rb") as f:
        out = None
        try:
            if dst:
                dst.parent.mkdir(parents=True, exist_ok=True)
                out = dst.open("xb")
            while True:
                j.check()
                b = f.read(4 * 1024 * 1024)
                if not b:
                    break
                if out:
                    out.write(b)
                if h:
                    h.update(b)
                done += len(b)
                if hashing or size > 8 * 1024 * 1024:
                    j.report(done / max(1, size), title)
        finally:
            if out:
                out.close()
    if size != done:
        raise ValueError("Tệp đã thay đổi trong khi sao chép.")
    if dst:
        shutil.copystat(src, dst)
    return h.hexdigest() if h else None


def root_for(path):
    if (
        path.parent.name == STATE
        and (path.parent.parent / MANIFEST).is_file()
        and (path.name == "project.json" or PENDING.fullmatch(path.name))
    ):
        return path.parent.parent


def paths(data, convert):
    """Transform only typed path fields, never dialogue, prompts or speaker names."""
    if isinstance(data.get("video"), dict):
        data["video"]["path"] = convert(data["video"]["path"], "source")
    elif data.get("video"):
        data["video"] = convert(data["video"], "source")
    for k in ("track", "selected_track"):
        if data.get(k):
            data[k] = convert(data[k], "input")
    if "settings" in data:
        data["settings"]["folder"] = convert(data["settings"]["folder"], "output")
    a = data.get("args", {})
    if data.get("mode") == "trim":
        a["p"] = convert(a["p"], "dest")
    if data.get("mode") == "drive":
        a["file"] = convert(a["file"], "input")
    if data.get("mode") == "merge":
        args = a["args"]
        args[0] = [convert(p, "input") for p in args[0]]
        args[1] = convert(args[1], "dest")
    return data


def decode(path, d):
    root = root_for(path)
    if not root:
        return d

    def convert(value, kind):
        if kind == "output":
            return str(root / OUTPUT)
        if kind == "source" and value != read(root / MANIFEST)["source"]:
            raise ValueError("Mốc lưu thuộc video khác.")
        return str(
            inside(root, value, (OUTPUT,) if kind == "dest" else (SOURCE, OUTPUT))
        )

    return paths(d, convert)


def encode(path, d):
    root = root_for(path)
    if not root:
        return d

    def convert(value, kind):
        if kind == "output":
            return OUTPUT
        p = Path(value).resolve()
        if kind == "dest":
            return OUTPUT + "/" + safe_name(p.name)
        try:
            ref = p.relative_to(root.resolve()).as_posix()
        except ValueError:
            raise ValueError(
                "Hãy đưa tệp vào Media của dự án trước khi sử dụng • " + p.name
            )
        inside(root, ref)
        return ref

    return paths(json.loads(json.dumps(d)), convert)


def validate(root, j):
    root = Path(root).resolve()
    manifest = read(root / MANIFEST)
    if manifest.get("format") != FORMAT or not re.fullmatch(
        "[a-f0-9]{64}", manifest.get("key", "")
    ):
        raise ValueError("Phiên bản thư mục dự án chưa được hỗ trợ.")
    for d in (STATE, SOURCE, OUTPUT, VOICES):
        base = root / d
        if d in (OUTPUT, VOICES) and not base.exists():
            base.mkdir()
        if not base.is_dir() or linked(base):
            raise ValueError("Thiếu thư mục hoặc có liên kết • " + d)
        for parent, dirs, files in os.walk(base):
            j.check()
            if any(linked(Path(parent) / n) for n in dirs + files):
                raise ValueError("Dự án chứa liên kết ngoài. Hãy sao chép tệp thật.")
    video = inside(root, manifest["source"], (SOURCE,))
    if (
        not video.is_file()
        or video.stat().st_size != manifest["size"]
        or transfer(video, None, j, "Kiểm tra video nguồn", True) != manifest["sha256"]
    ):
        raise ValueError(
            "Video nguồn thiếu hoặc đã thay đổi. Chép lại đúng bản gốc vào Media. Mốc lưu vẫn được giữ."
        )
    home = root / STATE
    project = decode(home / "project.json", read(home / "project.json"))
    if project["video"]["key"] != manifest["key"]:
        raise ValueError("Video và dữ liệu dự án không khớp.")
    from .transcript33 import load_rows
    if not isinstance(load_rows(home,project), list):
        raise ValueError("Thiếu bảng phụ đề.")
    for p in home.glob("*pending*.json"):
        if not PENDING.fullmatch(p.name):
            continue
        d = decode(p, read(p))
        uid = d.get("uid")
        if (
            d.get("mode") in ("auto", "ocr", "deep")
            and uid
            and re.fullmatch("[0-9a-f]{32}", uid)
        ):
            work = home / ("work_" + uid)
            if (work / "scan.json").exists():
                name = read(work / "scan.json")["file"]
                if (
                    not re.fullmatch("ocr-[a-f0-9]{64}[.]json", name)
                    or not (work / name).is_file()
                ):
                    raise ValueError(
                        "Thiếu mốc quét OCR. Kiểm tra lại bản sao thư mục dự án."
                    )
        if uid and (
            not re.fullmatch("[a-f0-9]{32}", uid)
            or not (home / ("work_" + uid)).is_dir()
        ):
            raise ValueError("Chưa chép đủ mốc xử lý • " + p.name)
    return video, manifest, project


def import_media(root, path, j):
    p = Path(path).resolve()
    if any(p.is_relative_to(root / k) for k in (SOURCE, OUTPUT)):
        return p
    if not p.is_file():
        raise ValueError("Không tìm thấy " + str(p))
    st = p.stat()
    key = digest([str(p), st.st_size, st.st_mtime_ns])[:16]
    dest = root / SOURCE / key / safe_name(p.name)
    if dest.exists() and dest.stat().st_size == st.st_size:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        tmp = Path(td) / dest.name
        transfer(p, tmp, j, "Chép tệp bổ sung • " + p.name)
        side = p.with_suffix(".timing.json")
        if p.suffix.lower() == ".mp3" and side.is_file():
            transfer(side, tmp.with_suffix(".timing.json"), j, "Chép thời gian giọng")
            tmp.with_suffix(".timing.json").replace(dest.with_suffix(".timing.json"))
        tmp.replace(dest)
    return dest


def create(dest, v, home, voices, output, oldroot, j):
    dest = Path(dest).resolve()
    home = Path(home).resolve()
    video = Path(v["path"]).resolve()
    if (
        dest.exists()
        or dest.is_relative_to(home)
        or (oldroot and dest.is_relative_to(oldroot))
    ):
        raise ValueError("Chọn tên thư mục mới bên ngoài dự án đang mở.")
    if not dest.parent.is_dir():
        raise ValueError("Chọn thư mục lưu có sẵn.")
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".dub-create-") as td:
        root = Path(td) / "project"
        for sub in (STATE, SOURCE, OUTPUT, VOICES):
            (root / sub).mkdir(parents=True)
        source = root / SOURCE / safe_name(video.name)
        before = video.stat()
        if (
            not oldroot
            and digest([str(video), before.st_size, before.st_mtime_ns]) != v["key"]
        ):
            raise ValueError(
                "Video đã thay đổi. Mở lại đúng video trước khi tạo dự án."
            )
        sha = transfer(video, source, j, "Sao chép video nguồn", True)
        if before.st_mtime_ns != video.stat().st_mtime_ns or (
            oldroot and sha != read(oldroot / MANIFEST)["sha256"]
        ):
            raise ValueError("Video đã thay đổi khi sao chép.")
        source_ref = source.relative_to(root).as_posix()
        manifest = dict(
            format=FORMAT,
            key=v["key"],
            source=source_ref,
            size=before.st_size,
            sha256=sha,
        )
        write(root / MANIFEST, manifest)
        j.report(0, "Lưu phụ đề, lịch sử và mốc xử lý")
        for p in home.rglob("*"):
            j.check()
            if linked(p):
                raise ValueError("Không thể đóng gói liên kết • " + p.name)
            if not p.is_file() or p.name.endswith(("-shm", "-wal", "-journal")):
                continue
            to = root / STATE / p.relative_to(home)
            if p.suffix == ".sqlite":
                import sqlite3
                from contextlib import closing

                to.parent.mkdir(parents=True, exist_ok=True)
                with closing(sqlite3.connect(p)) as db, closing(
                    sqlite3.connect(to)
                ) as copy:
                    db.backup(copy)
            else:
                transfer(p, to, j, "Chép dữ liệu dự án")
        state = root / STATE
        project = read(state / "project.json")
        jobs = [state / "project.json"] + [
            p for p in state.glob("*pending*.json") if PENDING.fullmatch(p.name)
        ]
        needed = set()
        if oldroot:
            for sub in (OUTPUT, VOICES, SOURCE):
                for p in (oldroot / sub).rglob("*"):
                    if p == video or not p.is_file():
                        continue
                    if linked(p):
                        raise ValueError("Không chép liên kết.")
                    transfer(p, root / p.relative_to(oldroot), j, "Chép " + p.name)
        else:
            # Only collect voices used by the active transcript or recorded jobs.
            from tts.tts_cache import plan

            from .transcript33 import load_rows
            rows = load_rows(state, project)
            try:
                tasks, _ = plan(rows, project["settings"]["tts"], voices, job=j)
                needed.update(t[0].name for t in tasks)
            except ValueError:
                pass
            for p in jobs:
                needed.update(read(p).get("files", []))
            for i, n in enumerate(sorted(needed)):
                j.check()
                if i % 100 == 0:
                    j.report(i / max(1, len(needed)), f"Chép giọng • {i}/{len(needed)}")
                if WAV.fullmatch(n) and (voices / n).is_file():
                    transfer(voices / n, root / VOICES / n, j, "Chép giọng")
            name = safe_name(project.get("name", video.stem))
            base = Path(output) / name
            if base.is_dir() and not linked(base):
                for p in base.iterdir():
                    if (
                        p.is_file()
                        and not linked(p)
                        and (
                            p.name
                            in (
                                name + "_VI.mp4",
                                name + "_transcript.txt",
                                name + "_thong_tin.txt",
                            )
                            or (
                                p.name.startswith(name + "_")
                                and p.suffix == ".mp3"
                                and p.with_suffix(".timing.json").is_file()
                            )
                        )
                    ):
                        transfer(p, root / OUTPUT / name / p.name, j, "Chép bản xuất")
                        if p.suffix == ".mp3":
                            transfer(
                                p.with_suffix(".timing.json"),
                                (root / OUTPUT / name / p.name).with_suffix(
                                    ".timing.json"
                                ),
                                j,
                                "Chép mốc giọng",
                            )

            def convert(value, kind):
                if kind == "source":
                    return source_ref
                if kind == "output":
                    return OUTPUT
                if kind == "dest":
                    return OUTPUT + "/" + safe_name(Path(value).name)
                src = Path(value).resolve()
                if src == video:
                    return source_ref
                if (
                    src.parent == base.resolve()
                    and (root / OUTPUT / name / src.name).exists()
                ):
                    return (Path(OUTPUT) / name / src.name).as_posix()
                if not src.is_file():
                    raise ValueError(
                        "Thiếu tệp liên kết. Khôi phục tệp hoặc bỏ chọn trước khi tạo dự án • "
                        + str(src)
                    )
                return import_media(root, src, j).relative_to(root).as_posix()

            for p in jobs:
                d = paths(read(p), convert)
                if d.get("uid") and re.fullmatch("[a-f0-9]{32}", d["uid"]):
                    (state / ("work_" + d["uid"])).mkdir(exist_ok=True)
                write(p, d)
            for p in state.glob("work_*/track.json"):
                r = read(p)
                if Path(r["file"]).is_file():
                    r["file"] = convert(r["file"], "input")
                    r["sha256"] = checksum(root / r["file"], j)
                    write(p, r)
        j.check()
        seal_parts(root, j)
        j.check()
        if dest.exists():
            raise ValueError("Thư mục đích đã tồn tại.")
        root.rename(dest)
    return dest


def checksum(path, j):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            j.check()
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def seal_parts(root, j):
    for p in (root / STATE).glob("work_*/*.mp4"):
        if not re.fullmatch(r"[a-f0-9]{64}\.\d+\.mp4", p.name):
            continue
        meta = p.with_suffix(".json")
        if not meta.exists():
            continue
        state = json.loads(meta.read_text("utf8"))
        if isinstance(state, list) and state == [
            p.stat().st_size,
            p.stat().st_mtime_ns,
        ]:
            write(meta, dict(size=p.stat().st_size, sha256=checksum(p, j)))
