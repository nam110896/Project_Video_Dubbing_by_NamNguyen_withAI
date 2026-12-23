"""Durable local scheduler. Only Dashboard claims jobs. Child processes own progress."""

from pathlib import Path
import sqlite3, json, time, uuid, re
from config.settings import DATA

ROOT = DATA / "Studio21" / "Queue"
MODES = {
    "translate310":"Transcript → Translate",
    "dub310":"Transcript → Translate → MP4",
    "auto": "Auto • 3.0.0",
    "full301": "Auto Process",
    "review301": "OCR → TXT → AI",
    "mux301": "Voice → MP4",
    "ocr": "OCR → TXT",
    "review": "OCR + AI → TXT",
    "voice": "Voice → MP3",
    "mp4": "Transcript → MP3 → MP4",
    "export": "Export MP4",
    "resume": "Resume",
    "book": "Book → Audio",
}


def natural(x):
    return [int(v) if v.isdigit() else v.casefold() for v in re.split(r"(\d+)", str(x))]


def encode(d):
    return json.dumps(d, ensure_ascii=False)


def clock(seconds):
    h, rest = divmod(int(seconds), 3600)
    return f"{h}:{rest // 60:02}:{rest % 60:02}"


def signature(p):
    s = Path(p).stat()
    return [s.st_size, s.st_mtime_ns]


class Store:
    def __init__(self, root=ROOT):
        root.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(root / "queue.db", timeout=5)
        self.con.row_factory = sqlite3.Row
        self.con.executescript("""
  PRAGMA journal_mode=WAL;
  PRAGMA synchronous=FULL;
  CREATE TABLE IF NOT EXISTS jobs(
   id TEXT PRIMARY KEY,pos INTEGER,name TEXT,mode TEXT,source TEXT,config TEXT,
   status TEXT DEFAULT 'waiting',pct INTEGER DEFAULT 0,note TEXT DEFAULT '',
   marker TEXT DEFAULT '',command TEXT DEFAULT '',output TEXT DEFAULT '',
   started REAL DEFAULT 0,ended REAL DEFAULT 0,heartbeat REAL DEFAULT 0);
  CREATE UNIQUE INDEX IF NOT EXISTS exclusive_run ON jobs(status) WHERE status='running';
  CREATE TABLE IF NOT EXISTS events(id TEXT,at REAL,note TEXT);
  CREATE INDEX IF NOT EXISTS history ON events(id);
  """)

    def all(self):
        return [dict(r) for r in self.con.execute("select * from jobs order by pos")]

    def get(self, i):
        r = self.con.execute("select * from jobs where id=?", (i,)).fetchone()
        return dict(r) if r else None

    def event(self, i, msg):
        self.con.execute("insert into events values(?,?,?)", (i, time.time(), msg))

    def history(self, i):
        return list(
            self.con.execute("select at,note from events where id=? order by at", (i,))
        )

    def add(self, name, mode, source, cfg, edit=None):
        assert mode in MODES
        i = edit or uuid.uuid4().hex
        with self.con:
            vals = (name, mode, str(source), encode(cfg), i)
            if edit:
                if not self.con.execute(
                    """update jobs set name=?,mode=?,source=?,config=?,status='waiting',
    marker='',pct=0,note='',output='',started=0,ended=0 where id=? and status!='running'""",
                    vals,
                ).rowcount:
                    raise ValueError("Project đang chạy")
            else:
                self.con.execute(
                    "insert into jobs(name,mode,source,config,id,pos) values(?,?,?,?,?,(select coalesce(max(pos),0)+1 from jobs))",
                    vals,
                )
            self.event(i, "Save • " + name)
        return i

    def change(self, i, **kw):
        if not set(kw) <= set(
            "status pct note marker command output started ended heartbeat pos source config".split()
        ):
            raise ValueError()
        with self.con:
            self.con.execute(
                "update jobs set " + ",".join(k + "=?" for k in kw) + " where id=?",
                (*kw.values(), i),
            )
            if "status" in kw:
                self.event(i, kw["status"] + " • " + kw.get("note", ""))

    def remove(self, i):
        with self.con:
            self.con.execute("delete from jobs where id=? and status!='running'", (i,))

    def move(self, i, to):
        rows = self.all()
        ids = [r["id"] for r in rows]
        if i not in ids or not 0 <= to < len(ids) or self.get(i)["status"] == "running":
            return
        ids.remove(i)
        ids.insert(to, i)
        with self.con:
            self.con.executemany("update jobs set pos=? where id=?", enumerate(ids, 1))

    def run_seconds(self, now=None):
        """Seconds each job spent running since it was last saved, pauses excluded.

        An interrupted session has no reliable end time, so that attempt is not counted.
        """
        total, started = {}, {}
        for i, at, note in self.con.execute("select id,at,note from events order by at,rowid"):
            if note.startswith("Save •"):
                total.pop(i, None)
                started.pop(i, None)
            elif note == "Run FIFO":
                started[i] = at
            elif i in started:
                begin = started.pop(i)
                if "Phiên trước bị ngắt" not in note:
                    total[i] = total.get(i, 0) + at - begin
        now = time.time() if now is None else now
        for i, begin in started.items():
            total[i] = total.get(i, 0) + now - begin
        return total

    def add_voice_exports(self, ids=None):
        """Queue one Voice → MP4 job for each finished voice job; returns (added, skipped).

        The job reuses the saved MP3 and its timing file, so nothing is synthesised again.
        """
        rows = self.all()
        queued = {json.loads(r["config"]).get("track") for r in rows if r["mode"] == "mux301"}
        added = skipped = 0
        for r in rows:
            if r["mode"] != "voice" or r["status"] != "done" or (ids and r["id"] not in ids):
                continue
            track = Path(r["output"] or "")
            if (str(track) in queued or track.suffix.lower() != ".mp3" or not track.is_file()
                    or not track.with_suffix(".timing.json").is_file()):
                skipped += 1
                continue
            old = json.loads(r["config"])
            cfg = {k: old[k] for k in ("settings", "video", "sig", "batch") if k in old}
            cfg.update(track=str(track), track_sig=signature(track), overwrite=True)
            self.add(r["name"], "mux301", r["source"], cfg)
            queued.add(str(track))
            added += 1
        return added, skipped

    def claim(self, prefer=None):
        with self.con:
            self.con.execute("BEGIN IMMEDIATE")
            if self.con.execute("select 1 from jobs where status='running'").fetchone():
                return
            r = self.con.execute(
                "select id from jobs where status='waiting' and (? is null or id=?) order by pos limit 1",
                (prefer, prefer),
            ).fetchone()
            if not r:
                return
            now = time.time()
            self.con.execute(
                "update jobs set status='running',started=?,ended=0,heartbeat=?,command='',note='…' where id=?",
                (now, now, r[0]),
            )
            self.event(r[0], "Run FIFO")
            return r[0]

    def recover(self):
        for r in self.all():
            if r["status"] == "running":
                self.change(
                    r["id"],
                    status="paused",
                    note="Phiên trước bị ngắt • Resume",
                    ended=time.time(),
                )
