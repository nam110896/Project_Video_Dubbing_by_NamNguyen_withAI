"""Film-local preferences and recoverable drafts. Secret fields never enter state."""

import json, logging, shutil, time
from config.settings import DATA, digest, TITLE
from core.subtitle_manager import atomic
from core.transcript33 import load_rows, save_rows
from core.watermark import checked
from .widgets import *
from . import defaults
from core import portable16 as pack, projects25


def put(path, obj):
    atomic(path, json.dumps(pack.encode(path,obj), ensure_ascii=False))


def read(path, default=None):
    if not path.exists():
        return default
    try:
        obj = json.loads(path.read_text("utf8"))
        if not isinstance(obj, dict):
            raise ValueError()
        return pack.decode(path,obj)
    except (ValueError, OSError):
        shutil.copy2(path, path.with_suffix(f".{time.time_ns()}.bad"))
        raise ValueError(f"Cấu hình lỗi, đã sao lưu {path.name}")


class Workspace(Page):
    def __init__(self, m):
        super().__init__(m)
        self.root = DATA / "Studio21"
        self.home = self.root / "Draft"
        if getattr(m,"background30",False):
            self.home = self.root / "Queue"/"RunnerDraft"
        self.failed_home = None
        self.session = self.root / ("Queue/worker.json" if getattr(m,"background30",False) else "session.json")
        self.profiles = self.root / "Profiles"
        self.profiles.mkdir(parents=True, exist_ok=True)
        self.profile = combo(
            ["default", "anime", "movie"]
            + [
                p.stem
                for p in self.profiles.glob("*.json")
                if p.stem not in ("default", "anime", "movie")
            ]
        )
        self.profile.setEditable(True)
        self.active = "default"
        self.last = ""
        self.known = combo([])
        self.known.setMinimumContentsLength(18)
        self.known.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        row(self.box, self.known, btn("Mở phim đã lưu", self.open_saved))
        self.refresh_known()
        self.dirty = False
        self.busy = True
        title(self.box, "Dự án • Tự lưu theo video")
        self.note = label("")
        self.box.addWidget(self.note)
        row(
            self.box,
            btn("Tiếp tục phim gần nhất", self.resume, True),
            btn("Xem tệp dự án", self.open_dir),
        )
        row(
            self.box,
            self.profile,
            btn("Save Profile", self.store),
            btn("Load Profile", self.load_profile),
        )
        row(
            self.box,
            btn("Reset to Defaults", self.reset),
            btn("Phục hồi bảng trước", self.undo),
        )
        self.box.addWidget(
            label(
                "Mỗi phim có thư mục riêng. Video gốc được liên kết theo đường dẫn. Nhập tên mới để tạo hồ sơ. Hồ sơ chỉ chứa thiết lập, không chứa khóa API."
            )
        )
        self.box.addStretch()
        self.watch = QTimer(self)
        self.watch.setInterval(150)
        self.watch.timeout.connect(self.tick)
        self.delay = QTimer(self)
        self.delay.setSingleShot(True)
        self.delay.timeout.connect(self.flush)
        m.editor.table.itemChanged.connect(self.mark)
        m.lab.source.textChanged.connect(self.mark)

    def refresh_known(self, selected=None):
        # The list includes old projects before they have been migrated.
        self.known.clear()
        seen = set()
        items = sorted(projects25.entries(self.root),
                       key=lambda item: (item[0].parent.name == "Projects", item[2]),
                       reverse=True)
        for home, v, _ in items:
            identity = (v["path"], v["key"])
            if identity in seen:
                continue
            seen.add(identity)
            name = home.name if home.parent.name == "Projects" else Path(v["path"]).stem + " • Dự án cũ"
            self.known.addItem(name, str(home))
            self.known.setItemData(self.known.count()-1, str(home) + "\n" + v["path"], Qt.ToolTipRole)
        if selected is not None:
            value = str(selected)
            if self.known.findData(value) < 0:
                self.known.insertItem(0, Path(value).name, value)
            self.known.setCurrentIndex(self.known.findData(value))

    def mark(self, *args):
        if not self.busy:
            self.dirty = True
            self.delay.start(500)

    def snapshot(self):
        m = self.m
        return dict(
            base=defaults.capture(m),
            delogo=m.output.delogo.isChecked(),
            intro=m.ocr.intro.text(),
            outro=m.ocr.outro.text(),
            tts=m.studio.cfg(),
            folder=m.output.path.text(),
            quality=m.output.quality.currentIndex(),
            fast=m.output.fast.isChecked(), quick_mp4=m.output.mp4_mode.currentIndex()==1,
            quick_original_pct=m.output.quick_original_pct.value(),
            lab=m.lab.config(),
            language_translator=m.ocr.language_translator.currentText(),
            encode=m.encode.config(),
            pause=m.pause.value(),
            loud=m.loud.isChecked(),
            ai=m.deep_model.currentText(),
            steps=m.options.state(),
            cleaning_mode=m.options.cleaning302.currentData(),
        )

    def apply(self, d):
        m = self.m
        from core.reading_range import parse_skip

        for field in ("intro", "outro"):
            parse_skip(d[field])
        if (
            not 0 <= d["pause"] <= 2
            or d["tts"]["backend"]
            not in ("VieNeu-TTS", "Edge TTS", "Piper", "Local API", "Azure", "Google")
            or not 1 <= d["lab"]["batch"] <= 100
            or not 1024 <= d["lab"]["context"] <= 65536
        ):
            raise ValueError("Cấu hình dự án ngoài giới hạn.")
        defaults.apply(m, defaults.validate(m, d["base"]))
        m.ocr.intro.setText(d["intro"])
        m.ocr.outro.setText(d["outro"])
        m.studio.restore(d["tts"])
        m.output.path.setText(str(self.portable/pack.OUTPUT) if getattr(self,"portable",None) else d["folder"])
        m.output.quality.setCurrentIndex(d["quality"])
        m.output.fast.setChecked(d["fast"])
        m.output.delogo.setChecked(bool(d.get("delogo") and m.player.view.masks))
        m.output.restore_mp4_mode(d)
        m.lab.restore(d["lab"])
        from core.offline_nmt import NAME as NMT
        selected = d.get("language_translator", NMT)
        m.ocr.language_translator.setCurrentText(selected if m.ocr.language_translator.findText(selected) >= 0 else NMT)
        m.encode.restore(d["encode"])
        m.pause.setValue(d["pause"])
        m.loud.setChecked(d["loud"])
        m.deep_model.setCurrentText(d["ai"])
        m.options.restore(d.get("steps", {}))
        m.options.cleaning302.setCurrentIndex(max(0,m.options.cleaning302.findData(d.get("cleaning_mode","balanced"))))

    def start(self):
        initial = self.snapshot()
        self.global_cfg = initial
        m = self.m
        try:
            s = read(self.session, {})
            self.active = s.get("profile", "default")
            self.profile.setCurrentText(self.active)
            self.last = s.get("last", "")
            self.global_cfg = s.get("global", initial)
            self.apply(self.base())
            if "size" in s:
                m.resize(*s["size"])
            self.restore_tab(s)
            self.restore_files()
            self.note.setText("Phim gần nhất • " + (self.last or "Chưa mở video"))
        except Exception as e:
            self.note.setText("Kiểm tra cấu hình • " + str(e))
            m.status.setText(self.note.text())
        self.prev = None
        self.busy = False
        self.watch.start()

    def restore_tab(self, data):
        tabs = self.m.tabs
        if "tab_name" in data:
            index = next((i for i in range(tabs.count()) if (self.m.tab_keys[i] if hasattr(self.m,"tab_keys") else tabs.tabText(i)) == data["tab_name"]), 0)
        else:
            index = data.get("tab", 0)
            index = 0 if index == 6 else index - 1 if index > 6 else index
        tabs.setCurrentIndex(max(0, min(index, tabs.count()-1)))

    def remember_folder(self, path):
        """A folder picked by hand also becomes the start folder of new projects.

        A saved named profile still wins, because base() reads it first.
        """
        self.global_cfg = dict(self.global_cfg, folder=str(path))
        self.mark()

    def base(self):
        return read(self.profile_path(self.active), self.global_cfg)

    def profile_path(self, name):
        import re

        if not re.fullmatch(r"[\w -]{1,64}", name):
            raise ValueError("Tên hồ sơ chỉ dùng chữ, số, khoảng trắng, dấu - và _")
        return self.profiles / (name + ".json")

    def store(self):
        n = self.profile.currentText().strip()
        p = self.profile_path(n)
        if p.exists() and not self.m.ask("Cập nhật hồ sơ " + n + "?"):
            return
        put(p, self.snapshot())
        self.active = n
        if self.profile.findText(n) < 0:
            self.profile.addItem(n)
        self.mark()
        self.note.setText("Đã lưu • " + n)

    def load_profile(self):
        self.active = self.profile.currentText().strip()
        self.apply(self.base())
        self.mark()

    def reset(self):
        if self.m.ask(
            "Đặt lại thiết lập hiện tại? Bảng phụ đề và hồ sơ đã lưu được giữ lại."
        ):
            self.apply(self.factory)
            self.mark()

    def open_dir(self):
        self.home.mkdir(parents=True, exist_ok=True)
        folder(self.portable or self.home)

    def open_saved(self):
        path = self.known.currentData()
        if path:
            self.m.load(path)

    def resume(self):
        if self.last:
            self.m.load(self.last)
        else:
            self.m.choose()

    def voice_dir(self):
        return self.portable/pack.VOICES if getattr(self,"portable",None) else DATA/"voices"

    def location(self, v):
        if getattr(self,"portable",None):return self.portable/pack.STATE
        return projects25.local_home(self.root, v)

    def restore_files(self):
        m = self.m
        p = self.home / "source.txt"
        source_meta = read(self.home / "source_name.json", {})
        m.lab.source_name = source_meta.get("name", "")
        m.lab.source_ext = source_meta.get("ext", ".txt")
        if m.lab.source_ext not in (".txt", ".srt"):
            m.lab.source_ext = ".txt"
        m.lab.original = p.read_bytes().decode("utf8") if p.exists() else ""
        m.lab.source.setPlainText(m.lab.original)
        m.lab.refresh()
        state = read(self.home / "project.json", {})
        if state.get("transcript", "").endswith("_transcript.txt"):
            m.editor.fill(load_rows(self.home, state))
            return
        d = read(self.home / "transcript.json", {})
        if d.get("rows"):
            m.editor.fill(d["rows"])

    def switch(self, v, data, home=None):
        self.busy = True
        try:
            self.last = v["path"]
            self.home = home if home is not None else self.location(v)
            self.home.mkdir(parents=True, exist_ok=True)
            self.refresh_known(self.portable or self.home)
            self.note.setText(str(self.portable or self.home))
            if not self.portable:
                self.m.setWindowTitle(TITLE + "  •  3.1.11  •  " + self.home.name)
            if hasattr(self.m, "project_location"):
                self.m.project_location.setText(str(self.portable or self.home))
            p = self.home / "project.json"
            d = read(p, {})
            self.m.output.tracks.setCurrentIndex(0)
            if not data:
                try:
                    self.apply(d.get("settings") or self.base())
                except Exception as e:
                    if p.exists():
                        shutil.copy2(p, p.with_suffix(f".{time.time_ns()}.invalid"))
                    self.apply(self.factory)
                    self.note.setText("Đã dùng mặc định do cấu hình lỗi • " + str(e))
                    self.m.status.setText(self.note.text())
                self.m.editor.names = d.get("glossary", "")
                self.m.editor.extend.setChecked(d.get("extend", True))
                self.m.output.name.setText(d.get("name", Path(self.last).stem))
                self.m.output.delogo.setChecked(
                    bool(d.get("delogo",self.m.output.delogo.isChecked()) and v.get("masks"))
                )
                try:
                    self.restore_files()
                except Exception:
                    self.failed_home = self.home
                    raise
                self.failed_home = None
                self.restore_tab(d)
            else:
                if data.get("settings"):
                    self.apply(data["settings"])
                self.m.lab.source_name = ""
                self.m.lab.source_ext = ".txt"
                self.m.lab.source.setPlainText(data.get("source", ""))
                self.m.lab.refresh()
            self.m.output.refresh_tracks((data or d).get("selected_track"))
            self.prev = None
        finally:
            self.busy = False
            self.mark()

    def tick(self):
        if self.busy:
            return
        try:
            m = self.m
            state = digest(
                [
                    self.snapshot(),
                    m.width(),
                    m.height(),
                    m.tabs.currentIndex(),
                    m.output.name.text(),
                    m.output.tracks.currentData(),
                    m.output.delogo.isChecked(),
                    m.editor.names,
                    m.editor.extend.isChecked(),
                ]
            )
            if self.prev != state:
                self.prev = state
                self.delay.start(500)
        except ValueError as e:
            self.note.setText(str(e))

    def archive(self, p):
        if p.exists():
            h = self.home / "History"
            h.mkdir(exist_ok=True, parents=True)
            shutil.copy2(p, h / (str(time.time_ns()) + p.suffix))

    def flush(self, force=False):
        if self.busy:
            return
        self.delay.stop()
        m = self.m
        try:
            if getattr(self,"portable",None) and not (self.portable/pack.MANIFEST).is_file():
                raise ValueError("Thư mục dự án không còn kết nối.")
            if self.home == getattr(self,"failed_home",None) and m.video:
                if not m.editor.table.rowCount():
                    return True  # Never save the empty editor over a failed import.
                raise ValueError("Chưa đọc được bảng đã lưu. Xuất TXT riêng trước khi mở lại dự án.")
            state = read(self.home / "project.json", {}) if m.video else {}
            info = {k:state[k] for k in ("transcript","ocr_metadata","text_sha256") if k in state}
            if self.dirty or force or (m.video and not info):
                rows = m.editor.rows()
                if m.video:
                    state["video"] = m.video
                    # A transcript-only FIFO worker reads the user's source verbatim.
                    # Keep the original metadata, spacing, timecodes and history.
                    if getattr(m, "route301", "") != "mp4":
                        info = save_rows(self.home, state, rows)
                else:
                    p = self.home / "transcript.json"
                    if p.exists() and read(p)["rows"] != rows:
                        self.archive(p)
                    put(p, dict(rows=rows))
                src = self.home / "source.txt"
                text = m.lab.raw()
                if src.exists() and src.read_bytes().decode("utf8") != text:
                    self.archive(src)
                if not src.exists() or src.read_bytes().decode("utf8") != text:
                    atomic(src, text)
                put(self.home / "source_name.json", dict(name=m.lab.source_name, ext=m.lab.source_ext))
            cfg = self.snapshot()
            if m.video:
                put(
                    self.home / "project.json",
                    dict(
                        video=m.video,
                        glossary=m.editor.names,
                        extend=m.editor.extend.isChecked(),
                        settings=cfg,
                        name=m.output.name.text(),
                        selected_track=m.output.tracks.currentData(),
                        tab=m.tabs.currentIndex(),
                        tab_name=m.tab_keys[m.tabs.currentIndex()] if hasattr(m,"tab_keys") else m.tabs.tabText(m.tabs.currentIndex()),
                        delogo=m.output.delogo.isChecked(),
                        **info,
                    ),
                )
            else:
                self.global_cfg = cfg
            put(
                self.session,
                {
                    "last": self.last,
                    "size": [m.width(), m.height()],
                    "tab": m.tabs.currentIndex(),
                    "tab_name": m.tab_keys[m.tabs.currentIndex()] if hasattr(m,"tab_keys") else m.tabs.tabText(m.tabs.currentIndex()),
                    "profile": self.active,
                    "global": self.global_cfg,
                },
            )
            self.dirty = False
            return True
        except Exception as e:
            self.dirty = True
            logging.exception("Autosave")
            m.status.setText("Chưa lưu • " + str(e))
            return False

    def send(self, rows):
        if self.m.editor.table.rowCount() and not self.m.ask(
            "Lưu bản cũ vào lịch sử và thay bảng phụ đề?"
        ):
            return
        if not self.flush(True):
            return
        self.m.show_rows(rows)
        self.flush(True)

    def undo(self):
        files = sorted((self.home / "History").glob("*.json"))
        if not files:
            raise ValueError("Chưa có phiên bản trước.")
        self.send(read(files[-1])["rows"])
