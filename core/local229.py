"""Local output inventory. Never recurse into a user output folder to delete it."""

import json, sqlite3, re, os, stat, logging
from contextlib import closing
from pathlib import Path
from config.settings import DATA


def identity(p):
    p = Path(p).absolute()
    for a in (p, *p.parents):
        st = a.lstat()
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 1024:
            raise ValueError("Liên kết")
    st = p.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise ValueError("Không phải tệp riêng")
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)


def key(p):
    return os.path.normcase(str(Path(p).absolute()))


def database():
    c = sqlite3.connect(DATA / "inventory229.sqlite", timeout=10)
    c.execute(
        "create table if not exists files (name text primary key, role text, stamp text)"
    )
    return c


def remember(*paths, role="output"):
    try:
        with closing(database()) as db, db:
            for p in paths:
                if not p:
                    continue
                try:
                    s = json.dumps(identity(p))
                except (OSError, ValueError):
                    continue
                db.execute(
                    "insert into files values (?,?,?) on conflict(name) do update set role=excluded.role,stamp=excluded.stamp where files.role!='input'",
                    (key(p), role, s),
                )
    except sqlite3.Error:
        logging.exception("Inventory")


def protect(*paths):
    remember(*(Path(p).resolve() for p in paths if p), role="input")


def fresh(p):
    if os.path.lexists(p):
        raise ValueError("Tệp đã tồn tại. Hãy chọn tên mới để giữ bản cũ.")


def historical(root):
    # Only identify previous bundles when the app report agrees with the actual MP4.
    if not root.is_dir() or root == root.parent:
        return
    for report in root.glob("*/*_thong_tin.txt"):
        try:
            if identity(report)[2] > 65536:
                continue
            s = report.read_text("utf-8-sig")
            stem = report.name[: -len("_thong_tin.txt")]
            v = report.with_name(stem + "_VI.mp4")
            if (
                not s.startswith("Quy trình • ")
                or "Tần suất OCR • " not in s
                or f"({identity(v)[2]} byte)" not in s
            ):
                continue
            yield report
            yield v
            yield report.with_name(stem + "_transcript.txt")
            a = Path(s.splitlines()[3].removeprefix("Bản đọc • "))
            if (
                a.parent == report.parent
                and a.suffix == ".mp3"
                and a.name.startswith(stem + "_")
            ):
                meta = a.with_suffix(".timing.json")
                if (
                    identity(meta)[2] < 50000000
                    and {"original", "voice", "fitted", "pace", "duration"}
                    <= json.loads(meta.read_text("utf8")).keys()
                ):
                    yield a
                    yield meta
        except (OSError, ValueError, IndexError, AttributeError):
            continue


def internal():
    rx = r"(?:(?:voices/[a-f0-9]{64}(?:\.(?:pace|fit))?\.wav|review196/[a-f0-9]{64}\.json|(?:raw|ocr)-[a-f0-9]{64}\.(?:srt|json))|Studio21/(?:session\.json|(?:Draft|Films/[a-f0-9]{24}|Projects/project-[^/]+)/(?:source\.txt|(?:project|transcript|source_name|voice_pending|pending_[a-f0-9]{32})\.json|lab\.sqlite(?:-wal|-shm|-journal)?|History/\d+\.(?:txt|json)|OCR/\d+/[^/]+_(?:raw_ocr|cleaned_ocr|transcript|review)\.(?:txt|srt))))"
    for pattern in [
        "voices/*",
        "review196/*",
        "ocr-*",
        "raw-*",
        "Studio21/session.json",
        "Studio21/Draft/**/*",
        "Studio21/Films/**/*",
        "Studio21/Projects/**/*",
    ]:
        for p in DATA.glob(pattern):
            if re.fullmatch(rx, p.relative_to(DATA).as_posix()):
                yield p


def inventory(roots=(), session=None):
    with closing(database()) as c:
        rows = {
            n: (r, tuple(json.loads(s))) for n, r, s in c.execute("select * from files")
        }
    result = {}

    def add(p, expected=None, kind="Nội bộ"):
        try:
            if any((a/"VideoDubber.project.json").is_file() or (a/"book.json").is_file() for a in Path(p).parents):return
            k = key(p)
            if k in rows and (rows[k][0] == "input" or expected is None):
                return
            if kind == "Đệm" and k in rows:
                return
            st = identity(p)
            if expected is not None and st != expected:
                return
            result[Path(p)] = (st, kind)
        except (OSError, ValueError):
            pass

    if session is not None:
        protected = set()
        for pending in (DATA/"Studio21").glob("**/*pending*.json"):
            try:
                protected.update(json.loads(pending.read_text("utf8"))["files"])
            except (OSError,ValueError,TypeError,KeyError):
                return {}
        for p, stamp in session.items():
            if Path(p).name in protected:
                continue
            if DATA in Path(p).parents:
                add(p, stamp, "Đệm")
    else:
        # Protect source video references retained by pre-inventory projects.
        for project in [*(DATA / "Studio21" / "Films").glob("*/project.json"),
                        *(DATA / "Studio21" / "Projects").glob("*/project.json")]:
            try:
                if identity(project)[2] < 32 * 1024**2:
                    source = json.loads(project.read_text("utf8"))["video"]["path"]
                    rows[key(Path(source).resolve())] = ("input", ())
            except (ValueError, KeyError, TypeError, OSError, RuntimeError):
                continue
        for n, (role, st) in rows.items():
            if role != "input":
                add(Path(n), st, "Đã ghi nhận")
        for p in internal():
            add(p,kind="Đệm" if "Studio21" not in p.parts else "Nội bộ")
        for root in roots:
            for p in historical(root):
                add(p, None, "Bản cũ")
    if session is None:
        for p in (DATA/"Studio21").glob("**/*pending*.json"):
            try:
                d=json.loads(p.read_text("utf8"))
                result.pop(p,None)
                for file in d.get("files",[]):result.pop(DATA/"voices"/Path(file).name,None)
                for txt in p.parent.glob("*_transcript.txt"):
                    result.pop(txt,None)
                for name in ("project.json","transcript.json","source.txt","source_name.json","lab.sqlite","lab.sqlite-wal","lab.sqlite-shm"):
                    result.pop(p.parent/name,None)
                for file in [d.get("track"),d.get("args",{}).get("file")]:
                    if file:
                        result.pop(Path(file),None)
                        result.pop(Path(file).with_suffix(".timing.json"),None)
            except (ValueError,TypeError,OSError,AttributeError):
                return {}
    return result


def remove(items):
    failed = []
    deleted = []
    with closing(database()) as db, db:
        for p, (stamp, kind) in items.items():
            try:
                if (
                    db.execute(
                        "select 1 from files where name=? and role='input'", (key(p),)
                    ).fetchone()
                    or identity(p) != stamp
                ):
                    failed.append(p)
                    continue
                p.unlink()
                deleted.append(p)
                db.execute("delete from files where name=?", (key(p),))
            except FileNotFoundError:
                pass
            except (OSError, ValueError):
                failed.append(p)
    return deleted, failed

def portable_cache(root):
    """Only explicitly selected voice fragments in the open, idle project."""
    from . import portable16 as pack
    root=Path(root)
    if not (root/pack.MANIFEST).is_file() or pack.linked(root):return {}
    state=root/pack.STATE
    if not state.is_dir() or pack.linked(state) or any(state.glob("*pending*.json")):return {}
    result={}
    for p in (root/pack.VOICES).glob("*.wav"):
        if pack.WAV.fullmatch(p.name):
            try:result[p]=(identity(p),"Đệm dự án")
            except (ValueError,OSError):pass
    return result
