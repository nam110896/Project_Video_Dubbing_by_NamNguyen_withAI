"""Queue dashboard and project editor. The editor never owns the FIFO process."""

import json, time, sys, os, shutil, uuid
from PySide6.QtCore import QProcess, QLockFile, QSettings
from PySide6.QtWidgets import QGridLayout, QFrame, QDialog, QMenu
from .widgets import *
from .main_window import EditorWindow
from .appearance28 import LIGHT
from core.queue30 import Store, ROOT, MODES, natural, signature, clock
from core.properties17 import Monitor
from config.settings import ROOT as INSTALL, digest
from core.subtitle_manager import atomic
from core.export_names import safe_name
from core import health
from . import process15
from .workspace import read

TRANSLATION = {
    "translate310":("Dịch transcript có sẵn","Translate existing transcript"),
    "dub310":("Dịch transcript → Tạo giọng → MP4","Translate existing transcript → Voice → MP4"),
}
FLOWS = {
    "full301": (
        "Đọc chữ → Tạo transcript → AI kiểm tra → Tạo giọng AI → Xuất MP4",
        "Read subtitles → Create transcript → AI review → Generate voice → Export MP4",
    ),
    "ocr": ("Tạo transcript TXT từ video", "Create a TXT transcript from video"),
    "review301": (
        "Tạo transcript từ video và dùng AI kiểm tra",
        "Create a transcript from video and review it with AI",
    ),
    "voice": (
        "Tạo MP3 từ transcript trong Biên tập",
        "Generate MP3 from the current editor transcript",
    ),
    "mp4": (
        "Tạo MP3 từ transcript rồi xuất MP4 lồng tiếng",
        "Generate MP3 from transcript, then export dubbed MP4",
    ),
    "mux301": (
        "Ghép video với bản giọng đã tạo hoặc MP3 có sẵn",
        "Combine video with a generated or existing MP3",
    ),
}

HINTS = {
    "full301": FLOWS["full301"],
    "ocr": (
        "Đọc chữ → Thanh lọc → Lưu TXT trong thư mục dự án",
        "Read subtitles → Clean up → Save project TXT",
    ),
    "review301": (
        "Đọc chữ → AI kiểm tra → Lưu TXT đã duyệt. Dừng trước bước tạo giọng.",
        "Read subtitles → AI review → Save checked TXT. Stop before generating voice.",
    ),
    "voice": (
        "Mở dự án có lời thoại hoặc nhập TXT/SRT trong Biên tập. Chọn giọng ở Giọng AI.",
        "Open a transcript project or import TXT/SRT in the editor. Choose a voice in AI Voice.",
    ),
    "mp4": (
        "Dùng TXT/SRT trong Biên tập → MP3 → MP4. Không quét lại hoặc tạo transcript mới.",
        "Use existing editor TXT/SRT → MP3 → MP4. No OCR or new transcript.",
    ),
    "mux301": (
        "Chọn MP3 đã căn theo video. App sẽ dùng trực tiếp bản giọng này.",
        "Select a timed MP3. The app will reuse it without generating speech.",
    ),
}


FLOWS.update(TRANSLATION)
HINTS.update(TRANSLATION)

def flow_name(d, k):
    return MODES[k] + "   ·   " + d.tr3(*FLOWS[k])


STATES = {
    "waiting": ("Chờ", "Waiting"),
    "paused": ("Tạm dừng", "Paused"),
    "running": ("Đang chạy", "Running"),
    "done": ("Hoàn tất", "Done"),
    "cancelled": ("Đã hủy", "Cancelled"),
    "error": ("Cần kiểm tra", "Error"),
}
DARK = """
QMainWindow,QWidget {background:#0e1722;color:#e3edf7;font:14px 'Segoe UI'}
QFrame#card {background:#152333;border:1px solid #2c4155;border-radius:14px;padding:4px}
QLabel {background:transparent}
QPushButton {background:#203448;border:1px solid #344c62;padding:9px 12px;border-radius:7px}
QPushButton:hover {background:#2b5061;border-color:#52c4ba}
QPushButton#primary {background:#07786a;color:white;border:1px solid #24aa95;font-weight:600}
QPushButton#primary:hover {background:#079081}
QTableWidget {background:#101d2a;alternate-background-color:#142332;border:0;selection-background-color:#205652;selection-color:white}
QHeaderView::section {background:#23374c;border:none;padding:8px;color:#c0d5e9}
QProgressBar {background:#2a4054;border:0;border-radius:6px;text-align:center;min-height:17px}
QProgressBar::chunk {background:#078d7c;border-radius:6px}
"""


class QueueTable(QTableWidget):
    def dropEvent(self, e):
        if e.source() != self:
            return
        n = self.rowAt(int(e.position().y()))
        self.dashboard.move_to(n if n >= 0 else self.rowCount() - 1)
        e.ignore()


class ProjectEditor(EditorWindow):
    queue_managed = True

    def __init__(self, d, page, record=None):
        self.d = d
        self.edit = record
        self.page30 = page
        self.dashboard_busy = lambda: bool(d.current)
        self.dashboard_protected = lambda: any(
            r["status"] not in ("done", "cancelled") for r in d.db.all()
        )
        super().__init__()
        from PySide6.QtWidgets import QGroupBox

        group = QGroupBox("Hàng đợi • FIFO")
        box = QVBoxLayout(group)
        for key, vi, en, default in [
            (
                "continue",
                "Tiếp tục dự án kế tiếp khi một lượt lỗi",
                "Continue on job failure",
                True,
            ),
            (
                "start",
                "Tự chạy các lượt đang chờ khi mở ứng dụng",
                "Run waiting jobs at startup",
                False,
            ),
            (
                "report",
                "Tự lưu báo cáo TXT sau khi chạy",
                "Save TXT report automatically",
                True,
            ),
        ]:
            x = QCheckBox(vi)
            x.setChecked(d.settings.value(key, default, type=bool))
            x.toggled.connect(lambda on, k=key: d.settings.setValue(k, on))
            box.addWidget(x)
        box.addWidget(
            label(
                "Các tùy chọn FIFO lưu ngay. Tác vụ bị gián đoạn luôn chờ Resume."
            )
        )
        box.addWidget(btn("Queue folder", lambda: folder(ROOT)))
        self.options.box.insertWidget(2, group)
        for widget in [group,*group.findChildren(QCheckBox),*group.findChildren(QLabel)]:
            self.appearance.widgets.append(widget)
            self.appearance.update_label(widget)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setWindowTitle("Video Dubber Pro   /   " + self.tabs.tabText(page))
        self.navigation.hide()
        self.download_ai.hide()
        self.install_ai.hide()
        self.mode = combo([])
        for key in FLOWS:
            self.mode.addItem(
                (
                    d.tr3(
                        "Auto Process   ·   Từ video gốc đến MP4 lồng tiếng",
                        "Auto Process   ·   From source video to dubbed MP4",
                    )
                    if key == "full301"
                    else flow_name(d, key)
                ),
                key,
            )
        if record and record["mode"] not in FLOWS:
            self.mode.addItem(MODES[record["mode"]], record["mode"])
        if record:
            self.mode.setCurrentIndex(self.mode.findData(record["mode"]))
        self.mode.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.mode.setMinimumContentsLength(23)
        lay = self.centralWidget().layout()
        top = QHBoxLayout()
        lay.insertLayout(0, top)
        top.addWidget(btn("‹  Dashboard", self.close))
        self.line30 = label("")
        self.line30.setTextFormat(Qt.PlainText)
        top.addWidget(self.line30, 1)
        if page in (0, self.book_index):
            if page == 0:
                top.addWidget(self.mode, 2)
                detail = QHBoxLayout()
                lay.insertLayout(1, detail)
                self.hint301 = label("")
                detail.addWidget(self.hint301, 1)
                tracks = self.output.tracks
                self.audio301 = combo([])
                self.audio301.setSizeAdjustPolicy(
                    QComboBox.AdjustToMinimumContentsLengthWithIcon
                )
                self.audio301.setMinimumContentsLength(18)
                self.audio301.setModel(tracks.model())
                self.audio301.setPlaceholderText(
                    d.tr3("Chọn bản giọng…", "Choose narration…")
                )
                self.audio301.activated.connect(tracks.setCurrentIndex)
                tracks.currentIndexChanged.connect(self.sync_audio)
                self.pick301 = btn(
                    d.tr3("Chọn MP3…", "Browse MP3…"), self.output.pick_track
                )
                self.reload301 = btn(
                    d.tr3("Tải lại", "Refresh"), self.output.refresh_tracks
                )
                detail.addWidget(self.audio301, 1)
                detail.addWidget(self.pick301)
                detail.addWidget(self.reload301)
                self.mode.currentIndexChanged.connect(self.flow_changed)
                self.flow_changed()
            top.addWidget(btn(d.tr3("Lưu dự án", "Save project"), self.save30))
            top.addWidget(btn("Run now", lambda: self.submit(True)))
            top.addWidget(
                btn(
                    "Add to Queue" if not record or not record.get("id") else "Save to Queue",
                    lambda: self.submit(False),
                    True,
                )
            )
        if page != 0:
            head = lay.itemAt(1).layout()
            for n in range(1, head.count()):
                if head.itemAt(n).widget():
                    head.itemAt(n).widget().hide()
        self.allowed = set(range(6)) if page == 0 else {page}
        if page == self.book_index:
            self.allowed.add(3)
        if page == 0:
            self.allowed.add(8)
        if page == 10:
            self.allowed.add(0)
        if page == 10:
            for n in (2, 3, 4):
                lay.itemAt(1).layout().itemAt(n).widget().show()
        self.tabs.setCurrentIndex(page)
        self.tabs.currentChanged.connect(self.reveal)
        self.reveal(page)
        self.monitor30 = QTimer(self)
        self.monitor30.timeout.connect(self.sync)
        self.monitor30.start(600)
        self.sync()

        self.appearance.language.currentIndexChanged.connect(self.language_changed)

    def language_changed(self,index):
        self.d.set_language(index)
        self.setWindowTitle("Video Dubber Pro   /   " + self.tabs.tabText(self.tabs.currentIndex()))
        for i,key in enumerate(FLOWS):
            self.mode.setItemText(i,flow_name(self.d,key))
        if hasattr(self,"hint301"):self.flow_changed()

    def sync_audio(self):
        tracks = self.output.tracks
        self.audio301.view().setRowHidden(0, True)
        self.audio301.setCurrentIndex(
            tracks.currentIndex() if tracks.currentData() else -1
        )
        self.audio301.setToolTip(str(tracks.currentData() or ""))

    def flow_changed(self):
        k = self.mode.currentData()
        self.hint301.setText(self.d.tr3(*HINTS[k]) if k in FLOWS else MODES[k])
        self.mode.setToolTip(self.hint301.text())
        for w in (self.audio301, self.pick301, self.reload301):
            w.setVisible(k == "mux301")
        if k == "mux301":
            self.output.refresh_tracks()
            self.sync_audio()

    def reveal(self, k):
        for i in range(self.tabs.count()):
            self.tabs.setTabVisible(i, i in self.allowed or i == k)
        self.player.setVisible(
            k in (0, 1, 2, 3, 4, 5, 10) and self.page30 != self.book_index
        )

    def sync(self):
        if (
            self.page30 == 0
            and self.mode.findData("resume") < 0
            and self.queue.currentData() not in (None, "once")
        ):
            self.mode.addItem(
                self.d.tr3("Tiếp tục lượt đang dở", "Resume checkpoint"), "resume"
            )
        self.line30.setText(
            self.d.running.text()
            if self.d.current
            else self.d.tr3("Tự lưu theo dự án", "Project autosave")
        )

    def save30(self):
        if self.worker:
            raise ValueError("Đang xử lý")
        if self.page30 == self.book_index:
            if not self.book.flush(True):
                raise ValueError(self.book.result_note.text())
        else:
            self.require()
            if self.mode.currentData() not in ("mp4","translate310","dub310","voice") and [w.value() for w in self.options.rect] != self.options.initial:
                self.options.apply_roi()
            if not self.workspace.flush(True):
                raise ValueError(self.status.text())
        self.status.setText("Đã lưu • Saved")

    def submit(self, now):
        if now and self.d.current:
            if not self.ask(self.d.tr3("FIFO đang chạy. Thêm dự án này vào cuối hàng đợi?", "FIFO is busy. Add this project to the end of the queue?")):
                return
            now = False
        request=None
        if self.page30==0 and self.mode.currentData() in TRANSLATION:
            from .translate_dialog import setup
            from core.translate import LANG
            render=self.mode.currentData()=="dub310"
            if not self.editor.rows() and not self.editor.load():return
            lang=self.ocr.engine.currentText().split(" •")[0]
            request=setup(self.editor,lang if lang in LANG else None,True,render)
            if not request:return
            if render:
                en=int(request["dest"]=="Anh")
                if self.studio.language.currentIndex()!=en:
                    self.studio.language.setCurrentIndex(en)
                    self.tabs.setCurrentIndex(3)
                    if not self.ask("Giọng AI • "+self.studio.backend.currentText()+" / "+self.studio.voices["A"].currentText()+"?"):return
        if self.page30==0 and self.mode.currentData() in ("voice","mp4","dub310","full301"):
            target310=Path(self.output.path.text().strip())
            if target310.is_dir() and shutil.disk_usage(target310).free<128*1024**2:
                self.tabs.setCurrentIndex(5)
                raise ValueError("Không đủ dung lượng ổ xuất")
            try:
                self.studio.ready310(interactive=True)
            except ValueError:
                self.tabs.setCurrentIndex(3)
                raise
            if self.studio.backend.currentText() in ("Google","Azure") and self.mode.currentData() in ("voice","full301"):
                self.tabs.setCurrentIndex(3)
                raise ValueError("Queue • Chọn giọng offline hoặc Edge TTS.")
        if self.page30 == 0 and self.mode.currentData() in ("mp4","dub310"):
            if self.worker:
                return
            if not self.video:
                self.choose()
                return
            from core.subtitle_manager import read_txt, read_srt, validate
            from core.video_exporter import check_name
            rows = self.editor.rows()
            if not rows:
                self.tabs.setCurrentIndex(2)
                self.status.setText(self.d.tr3("Chọn transcript có sẵn để tiếp tục.", "Choose an existing transcript to continue."))
                if not self.editor.load():return
                rows=self.editor.rows()
            try:
                validate(rows, self.video["duration"])
            except ValueError:
                self.tabs.setCurrentIndex(2)
                raise
            tts = self.studio.cfg()
            if tts["backend"] in ("Azure", "Google"):
                self.tabs.setCurrentIndex(3)
                choice, ok = QInputDialog.getItem(
                    self, "Giọng AI • AI Voice",
                    self.d.tr3("Dịch vụ có phí cần xác nhận thủ công. Chọn giọng offline cho Queue hoặc quay lại Giọng AI.",
                               "Paid speech requires manual confirmation. Choose an offline engine for Queue or go back."),
                    ["VieNeu-TTS", "Piper", self.d.tr3("Quay lại Giọng AI", "Back to AI Voice")], 2, False)
                if not ok or choice not in ("VieNeu-TTS", "Piper"):
                    return
                self.studio.backend.setCurrentText(choice)
                self.studio.ready310(interactive=True)
                tts = self.studio.cfg()
            if (tts["backend"] == "Local API" and not tts.get("local_model")) or any(
                not (tts["voices"].get(r["speaker"]) or tts["voices"].get("A")) for r in rows
            ):
                self.tabs.setCurrentIndex(3)
                self.info(self.d.tr3("Chọn giọng hoặc nhập tên model Local API trước khi thêm vào Queue.",
                                     "Choose a voice or enter the Local API model before queuing."))
                return
            target = Path(self.output.path.text().strip())
            if not target.is_absolute() or not target.is_dir() or not os.access(target, os.W_OK):
                self.tabs.setCurrentIndex(5)
                folder = QFileDialog.getExistingDirectory(self, self.d.tr3("Chọn thư mục xuất MP3 và MP4", "Choose MP3 and MP4 output folder"))
                if not folder:
                    return
                if not os.access(folder, os.W_OK):
                    raise ValueError("Không có quyền ghi • " + folder)
                self.output.path.setText(folder)
            try:
                check_name(self.output.name.text().strip() or self.workspace.home.name, "mp4")
            except ValueError:
                self.tabs.setCurrentIndex(5)
                raise
        self.save30()
        if self.page30 == self.book_index:
            b = self.book
            if b.shared.isChecked() and b.resume_button.isHidden():
                b.copy_settings()
            rows = b.checked_rows()
            if b.backend.currentText() in ("Azure","Google"):
                raise ValueError("Queue • Chọn giọng offline hoặc Edge TTS.")
            if not b.preflight(rows):
                return
            self.save30()
            if not b.consent(b.book_settings(),b.checked_rows()):return
            cfg = dict(options=b.book_settings(), text=digest(b.rows()),book_consent310=True)
            mode = "book"
            source = b.home
            name = b.name.text() or source.name
        else:
            mode = self.mode.currentData()
            source = self.workspace.portable or self.workspace.home
            name = self.output.name.text().strip() or source.name
            rows = self.editor.rows()
            if mode in ("auto", "review", "ocr", "full301", "review301"):
                self.importer.selected_roi()
                self.ocr.read_span()
                if rows and not self.ask(
                    "Quét lại và thay bảng hiện tại khi chạy? App lưu bản sao trong History."
                ):
                    return
            if mode in ("voice", "mp4") and not rows:
                raise ValueError(
                    "Mở dự án có transcript hoặc vào Biên tập → Nhập TXT/SRT trước khi tạo giọng."
                )
            if mode == "export" and not self.output.tracks.currentData() and not rows:
                raise ValueError("Chọn MP3 hoặc bảng thoại")
            cfg = dict(
                settings=self.workspace.snapshot(),
                video=self.video["path"],
                sig=signature(self.video["path"]),
                text=digest(rows),
                overwrite=bool(rows),
                track=None if mode == "mp4" else self.output.tracks.currentData(),
            )
            if request:
                from core.transcript310 import identity
                cfg.update(translation310=request,track=None,original310=identity(rows))
            if mode in ("auto","review","ocr","full301","review301"):
                from core.cleaning302 import snapshot314 as snapshot
                cfg["cleaning302"]=snapshot(self.options.cleaning302.currentData(),self.editor.names)
            if mode == "mux301":
                from core import narration

                track = Path(cfg.get("track") or "")
                if not track.is_file() or track.suffix.lower() != ".mp3":
                    raise ValueError(
                        "Chọn bản giọng đã tạo hoặc nhấn Chọn MP3 trước khi thêm vào Queue."
                    )
                cfg["track_sig"] = signature(track)
                try:
                    if not narration.verify(track, rows):
                        raise ValueError("Không có tệp thời gian .timing.json.")
                except ValueError as exc:
                    if not self.ask(
                        f"{exc}\n{track.name} • Ghép nhanh với âm gốc {self.output.quick_original_pct.value()}% và MP3 100%?\nChỉ dùng MP3 đã căn theo video (lệch tối đa 0,3 giây). Không kiểm tra từng câu hoặc xuất transcript kèm video."
                    ):
                        return
                    cfg["standalone301"] = True
                    cfg.pop("text")
            if mode == "resume":
                value = self.queue.currentData()
                if not value or value == "once":
                    raise ValueError("Chọn lượt đang dở ở cuối cửa sổ.")
                cfg["pending"] = Path(value).name
        i = self.d.db.add(
            name, mode, source, cfg, self.edit["id"] if self.edit else None
        )
        if self.close():
            self.d.refresh(i)
            if now:
                self.d.run_fifo(i)

    def closeEvent(self, e):
        super().closeEvent(e)
        if e.isAccepted():
            self.monitor30.stop()
            self.d.editor = None
            self.d.theme()
            self.d.raise_()


class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("VietDubPro", "Queue30")
        self.notice = health.warning()
        self.db = Store()
        self.lock = QLockFile(str(ROOT / "dashboard.lock"))
        self.singleton = self.lock.tryLock(0)
        lease = QLockFile(str(ROOT / "runner.lock"))
        if self.singleton and lease.tryLock(0):
            self.db.recover()
            lease.unlock()
        elif self.singleton:
            self.singleton = False
        self.pref = QSettings("VietDubPro", "Appearance28")
        self.en = self.pref.value("language", 0, type=int)
        self.setWindowTitle("Video Dubber Pro   •   3.1.12")
        screen = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1300, screen.width() - 24), min(785, screen.height() - 50))
        self.current = self.editor = self.proc = None
        self.active = self.once = self.quitting = False
        self.stats = Monitor()
        self.ids = []
        self.theme()
        pairs = {}
        def t(vi,en):
            pairs[vi] = pairs[en] = (vi,en)
            return self.tr3(vi,en)
        central = QWidget()
        self.setCentralWidget(central)
        body = QVBoxLayout(central)
        body.setContentsMargins(24, 20, 24, 18)
        body.setSpacing(14)
        brand = label("Video Dubber Pro   /   3.1.12")
        brand.setStyleSheet("font-size:23px;font-weight:700")
        self.machine = label("")
        self.machine.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row(body, brand, self.machine)
        panels = QHBoxLayout()
        panels.setSpacing(18)
        body.addLayout(panels, 1)

        def panel(weight):
            frame = QFrame()
            frame.setObjectName("card")
            box = QVBoxLayout(frame)
            box.setSpacing(10)
            panels.addWidget(frame, weight)
            return box

        left = panel(7)
        right = panel(3)
        self.summary = label("")
        self.summary.setStyleSheet("font-size:16px;font-weight:600")
        left.addWidget(self.summary)
        table = self.table = QueueTable(0, 5)
        table.dashboard = self
        table.setHorizontalHeaderLabels(
            ["#", t("Dự án", "Project"), "Mode", t("Trạng thái", "Status"), "%"]
        )
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col, width in [(0, 48), (2, 154), (3, 140), (4, 63)]:
            table.setColumnWidth(col, width)
        table.setAlternatingRowColors(True)
        table.setShowGrid(False)
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(42)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setDragDropMode(QAbstractItemView.InternalMove)
        table.cellDoubleClicked.connect(lambda *_: self.edit())
        table.itemSelectionChanged.connect(self.describe)
        left.addWidget(table, 1)
        self.detail = label("")
        self.detail.setTextFormat(Qt.PlainText)
        self.empty = label(
            t(
                "Chọn Create Project để thêm một phim hoặc sách. Dùng Tạo hàng loạt để chọn nhiều tập.",
                "Choose Create Project for a film or book, or Batch video to add multiple episodes.",
            )
        )
        self.empty.setAlignment(Qt.AlignCenter)
        self.empty.setStyleSheet("padding:28px;font-size:16px")
        left.addWidget(self.empty, 1)
        self.detail.setMinimumHeight(46)
        self.detail.setMaximumHeight(62)
        left.addWidget(self.detail)
        row(
            left,
            btn("↑", lambda: self.move_to(table.currentRow() - 1)),
            btn("↓", lambda: self.move_to(table.currentRow() + 1)),
            btn("Edit", self.edit),
            btn(t("Chi tiết", "Details"), self.details),
            btn(t("Thư mục", "Folder"), self.open_dir),
            btn("Remove", self.remove),
        )
        row(
            left,
            btn("Run FIFO", self.run_fifo, True),
            btn(t("Tạm dừng", "Pause"), self.pause),
            btn("Resume", self.resume),
            btn("Skip", lambda: self.signal("skip")),
            btn("Cancel", self.cancel_job),
        )
        row(
            left,
            btn("Stop after current", self.stop_after),
            btn("Retry failed", self.retry),
            btn("Clear completed", self.clear),
        )
        right.addWidget(btn("＋   Create Project", self.create, True))
        right.addWidget(btn(t("Mở dự án", "Open project"), self.open_project))
        right.addWidget(btn(t("Tạo hàng loạt", "Batch video"), self.batch))
        right.addWidget(btn(t("Cài đặt", "Settings"), lambda: self.open(8)))
        title(right, t("Công cụ", "Tools"))
        grid = QGridLayout()
        right.addLayout(grid)
        for n, (name, page) in enumerate(
            [
                ("Translation Lab", 6),
                ("Video Merger", 7),
                (t("Cắt video", "Trim"), 10),
                (t("Thử giọng", "Audition"), 9),
                (t("Tải AI", "Download AI"), -1),
                (t("Cài AI", "Install AI"), -2),
            ]
        ):
            grid.addWidget(btn(name, lambda p=page: self.open(p)), n // 2, n % 2)
        right.addWidget(btn("Property", lambda: self.open(11)))
        right.addStretch()
        right.addWidget(
            btn(t("Nhân bản cấu hình", "Duplicate settings"), self.duplicate)
        )
        right.addWidget(
            btn(
                t("Áp dụng mặc định cho dòng chọn", "Apply defaults to selected"),
                self.apply_defaults,
            )
        )
        right.addWidget(
            btn(t("Giọng đã xong → thêm lượt MP4", "Finished voices → add MP4 jobs"), self.export_voices)
        )
        right.addWidget(btn(t("Xuất báo cáo TXT", "Export report"), self.report))
        self.running = label("")
        self.running.setMaximumHeight(50)
        self.running.setTextFormat(Qt.PlainText)
        self.progress = QProgressBar()
        self.total = QProgressBar()
        bars = QHBoxLayout()
        bars.addWidget(self.running, 3)
        bars.addWidget(self.progress, 2)
        body.addLayout(bars)
        body.addWidget(self.total)
        self.language_pairs = [(w,pairs[w.text()]) for w in self.findChildren(QPushButton)+self.findChildren(QLabel) if w.text() in pairs]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(900)
        self.refresh()
        if not self.singleton:
            QTimer.singleShot(0, self.blocked)
        elif self.settings.value("start", False, type=bool) and any(
            r["status"] == "waiting" for r in self.db.all()
        ):
            QTimer.singleShot(0, self.run_fifo)

    def blocked(self):
        self.centralWidget().setEnabled(False)
        self.alert("Một cửa sổ hoặc tiến trình FIFO khác đang mở.")
        self.close()

    def theme(self):
        sheet = LIGHT if self.pref.value("theme", 0, type=int) else DARK
        if QApplication.primaryScreen().availableGeometry().height() < 830:
            sheet += "QPushButton {padding:5px 8px;font-size:13px;} QFrame#card {padding:1px;}"
        self.setStyleSheet(sheet)

    def set_language(self,index):
        self.en = int(index == 1)
        for widget,pair in self.language_pairs:
            widget.setText(pair[self.en])
        self.table.setHorizontalHeaderLabels(["#",self.tr3("Dự án","Project"),"Mode",self.tr3("Trạng thái","Status"),"%"])
        self.refresh()
        self.describe()

    def tr3(self, vi, en):
        return en if self.en else vi

    def alert(self, msg):
        QMessageBox.warning(self, "Video Dubber Pro", str(msg))

    def ask(self, msg):
        return (
            QMessageBox.question(
                self,
                "Video Dubber Pro",
                msg,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            == QMessageBox.Yes
        )

    def selected(self):
        return [
            self.db.get(self.ids[k.row()])
            for k in self.table.selectionModel().selectedRows()
            if k.row() < len(self.ids)
        ]

    def chosen(self):
        rows = self.selected()
        if len(rows) != 1:
            raise ValueError("Chọn một project • Select one project")
        return rows[0]

    def refresh(self, select=None):
        rows = self.db.all()
        t = self.table
        ids = [r["id"] for r in rows]
        self.empty.setVisible(not rows)
        t.setVisible(bool(rows))
        if ids != self.ids:
            t.clearSelection()
            self.ids = ids
            t.setRowCount(len(rows))
        for n, r in enumerate(rows):
            for k, value in enumerate(
                (
                    str(n + 1),
                    r["name"],
                    MODES[r["mode"]],
                    (self.tr3("Chờ bạn chọn", "Needs input") if r["status"] == "paused"
                     and r["note"].startswith("Chờ bạn chọn") else STATES[r["status"]][bool(self.en)]),
                    str(r["pct"]) + "%",
                )
            ):
                cell = t.item(n, k)
                if cell is None:
                    cell = QTableWidgetItem()
                    t.setItem(n, k, cell)
                if value != cell.text():
                    cell.setText(value)
                if k == 3 and not self.pref.value("theme", 0, type=int):
                    cell.setForeground(
                        QColor(
                            dict(
                                running="#53e2c6",
                                error="#ff968d",
                                done="#7ddca9",
                                paused="#ffcf70",
                            ).get(r["status"], "#bcd0e7")
                        )
                    )
        if select in ids:
            t.selectRow(ids.index(select))
        done = sum(r["status"] == "done" for r in rows)
        waiting = sum(r["status"] == "waiting" for r in rows)
        failed = sum(r["status"] == "error" for r in rows)
        self.summary.setText(
            f"Queue   /   {len(rows)}      •      {waiting} "
            + self.tr3("chờ", "waiting")
            + f"      •      {done} "
            + self.tr3("xong", "done")
            + f"      •      {failed} "
            + self.tr3("lỗi", "errors")
            + self.total_time()
        )
        self.total.setValue(round(sum(r["pct"] for r in rows) / max(1, len(rows))))
        self.total.setFormat("Queue   %p%")
        job = next((r for r in rows if r["status"] == "running"), None)
        self.progress.setValue(job["pct"] if job else 0)
        if job:
            self.setWindowTitle(
                f"Video Dubber Pro 3.1.12   •   {ids.index(job['id'])+1}/{len(ids)}   •   {job['name']}   •   {job['pct']}%"
            )
        else:
            self.setWindowTitle("Video Dubber Pro   •   3.1.12")
        self.running.setText(
            (job["name"] + "   /   " + job["note"])[:175]
            if job
            else self.notice
            or self.tr3(
                "Sẵn sàng  •  Run FIFO để bắt đầu", "Ready  •  Run FIFO to start"
            )
        )
        a = self.stats.sample({}, False)
        self.machine.setText(
            "CPU  "
            + str(a["system_cpu_pct"] or 0)
            + "%     /     RAM "
            + self.tr3("trống", "free")
            + f"  {(a['ram_available_bytes'] or 0)/2**30:.1f} GB     /     Disk  {shutil.disk_usage(ROOT).free/2**30:.1f} GB"
        )
        self.describe()

    def total_time(self):
        """Total processing time of the jobs still listed in the queue."""
        spent = self.db.run_seconds()
        ids = {r["id"] for r in self.db.all()}
        total = sum(v for i, v in spent.items() if i in ids)
        return (
            f"      •      {self.tr3('Tổng thời gian chạy', 'Total run time')} {clock(total)}"
            if total else ""
        )

    def export_voices(self):
        chosen = {r["id"] for r in self.selected()}
        added, skipped = self.db.add_voice_exports(chosen or None)
        self.refresh()
        self.alert(
            self.tr3(f"Đã thêm {added} lượt Voice → MP4.", f"Added {added} Voice → MP4 jobs.")
            + (self.tr3(f" Bỏ qua {skipped} lượt (đã có hoặc thiếu MP3/timing).",
                        f" Skipped {skipped} (already queued or MP3/timing missing).") if skipped else "")
            if added or skipped else
            self.tr3("Chưa có lượt tạo giọng (MP3) nào đã xong.", "No finished voice (MP3) job yet.")
        )

    def describe(self):
        rows = self.selected()
        self.detail.setText(
            (rows[0]["name"] + "   •   " + (rows[0]["note"] or rows[0]["source"]))[:220]
            if len(rows) == 1
            else self.tr3(
                "Chọn dự án để xem chi tiết. Kéo dòng để đổi thứ tự.",
                "Select a project for details. Drag to reorder.",
            )
        )

    def create(self):
        v, ok = QInputDialog.getItem(
            self,
            "Create Project",
            "Project",
            ["Video Dubbing", "Book Reading", "Batch Video", "Open Project"],
            0,
            False,
        )
        if ok:
            {
                "Video Dubbing": lambda: self.open(0),
                "Book Reading": lambda: self.open(12),
                "Batch Video": self.batch,
                "Open Project": self.open_project,
            }[v]()

    def open_project(self):
        path = QFileDialog.getExistingDirectory(
            self, "Project", str(ROOT.parent / "Projects")
        )
        if path:
            self.open(12 if (Path(path) / "book.json").exists() else 0, path)

    def open(self, page, path=None, record=None):
        if self.editor:
            self.editor.showNormal()
            self.editor.raise_()
            return
        if page < 0 and self.current:
            raise ValueError("Pause FIFO trước khi cài AI")
        e = self.editor = ProjectEditor(self, 8 if page < 0 else page, record)
        e.show()
        if path:
            if page == 12:
                e.book.open_project(Path(path))
            else:
                e.load(path)

                def loaded():
                    if self.editor is not e:
                        return
                    if e.worker:
                        QTimer.singleShot(120, loaded)
                        return
                    if e.video:
                        e.tabs.setCurrentIndex(0)
                        if record:
                            c = json.loads(record["config"])
                            if c.get("settings"):
                                e.workspace.apply(c["settings"])
                            e.output.name.setText(record["name"])
                            e.output.refresh_tracks(c.get("track"))

                QTimer.singleShot(120, loaded)
        if page < 0:
            (e.download_ai if page == -1 else e.install_ai).click()
        return e

    def edit(self):
        r = self.chosen()
        if r["status"] == "running":
            return self.details()
        c = json.loads(r["config"])
        source = r["source"]
        if c.get("batch"):
            home = ROOT.parent / "Projects" / c["batch"]
            if (home / "project.json").exists():
                source = home
            else:
                if self.editor:
                    return self.editor.raise_()
                e = self.open(0, record=r)
                e.batch_home = home
                e.load(source)

                def apply():
                    if self.editor is not e:
                        return
                    if e.worker:
                        QTimer.singleShot(120, apply)
                        return
                    if e.video:
                        e.workspace.apply(c["settings"])
                        e.output.name.setText(r["name"])

                QTimer.singleShot(120, apply)
                return
        self.open(12 if r["mode"] == "book" else 0, source, r)

    def defaults(self):
        path = ROOT.parent / "Profiles" / "default.json"
        cfg = read(path, {})
        if not cfg:
            if self.editor:
                cfg = self.editor.workspace.base()
            else:
                w = ProjectEditor(self, 8)
                cfg = w.workspace.snapshot()
                w.close()
        return cfg

    def batch(self):
        files = QFileDialog.getOpenFileNames(
            self, "Batch video", "", "Video (*.mp4 *.mkv *.mov *.avi *.m4v *.webm)"
        )[0]
        if not files:
            return
        files = sorted(set(files), key=natural)
        modes = ["full301", "ocr", "review301"]
        option, ok = QInputDialog.getItem(
            self, "Batch", "Mode", [flow_name(self, x) for x in modes], 0, False
        )
        if not ok:
            return
        mode = next(x for x in modes if flow_name(self, x) == option)
        cfg = self.defaults()
        if self.ask(
            f"{len(files)} video   /   {option}\n{self.describe_cfg(cfg)}\n\n"
            + "\n".join(Path(x).name for x in files[:10])
            + ("\n…" if len(files) > 10 else "")
            + "\n\nAdd all to Queue?"
        ):
            for f in files:
                self.add_video(f, mode, cfg)
            self.refresh()

    def add_video(self, f, mode, cfg, name=None):
        f = Path(f).resolve()
        name = name or f.stem
        key = "project-" + safe_name(name)[:45] + "-" + uuid.uuid4().hex[:10]
        from core.cleaning302 import snapshot314 as snapshot
        return self.db.add(
            name, mode, f, dict(batch=key, settings=cfg, video=str(f), sig=signature(f),cleaning302=snapshot(cfg.get("cleaning_mode","balanced")))
        )

    def duplicate(self):
        r = self.chosen()
        if r["mode"] == "book":
            raise ValueError("Dùng Đọc sách → Mới cho sách khác.")
        c = json.loads(r["config"])
        f = QFileDialog.getOpenFileName(
            self, "Video", "", "Video (*.mp4 *.mkv *.mov *.avi *.m4v *.webm)"
        )[0]
        if f and r["mode"] in ("mp4","voice","translate310","dub310"):
            # A copied transcript job must never silently turn into full OCR.
            self.open(0, f, record=dict(r, id=None, name=Path(f).stem))
            return
        if f:
            self.refresh(
                self.add_video(
                    f,
                    (
                        r["mode"]
                        if r["mode"]
                        in ("auto", "ocr", "review", "full301", "review301")
                        else "full301"
                    ),
                    c["settings"],
                    Path(f).stem + " (copy)",
                )
            )

    def describe_cfg(self, c):
        return (
            f"{c['base']['ocr']}   •   {c['base']['fps']}   •   {c['base']['threshold']}\nROI   {c['base']['roi']}   •   Mask   {c['base']['masks']}\n{c['tts']['backend']}   /   {c['tts']['voices']['A']}   •   "
            + (
                "Fast " + str(c["quick_original_pct"]) + "%"
                if c.get("quick_mp4")
                else "Normal"
            )
            + "\n"
            + str(c["folder"])
        )

    def apply_defaults(self):
        jobs = [
            r
            for r in self.selected()
            if r["status"] == "waiting"
            and not r["marker"]
            and r["mode"] not in ("book", "resume","dub310","translate310")
        ]
        if not jobs:
            return
        cfg = self.defaults()
        if self.ask(
            f"{len(jobs)} project • Apply all settings?\n" + self.describe_cfg(cfg)
        ):
            for r in jobs:
                c = json.loads(r["config"])
                c["settings"] = cfg
                if "cleaning302" in c:
                    c["cleaning302"]["mode"]=cfg.get("cleaning_mode","balanced")
                self.db.change(r["id"], config=json.dumps(c))

    def move_to(self, n):
        r = self.chosen()
        self.db.move(r["id"], n)
        self.refresh(r["id"])

    def remove(self):
        for r in self.selected():
            if self.editor and self.editor.edit and self.editor.edit["id"] == r["id"]:
                continue
            self.db.remove(r["id"])
        self.refresh()

    def clear(self):
        for r in self.db.all():
            if r["status"] == "done":
                self.db.remove(r["id"])
        self.refresh()

    def open_dir(self):
        r = self.chosen()
        c = json.loads(r["config"])
        p = Path(r["output"] or r["source"])
        if (
            not r["output"]
            and c.get("batch")
            and (ROOT.parent / "Projects" / c["batch"]).exists()
        ):
            p = ROOT.parent / "Projects" / c["batch"]
        folder(p if p.is_dir() else p.parent)

    def text(self, r):
        c = json.loads(r["config"])
        duration = (
            int((r["ended"] or time.time()) - r["started"]) if r["started"] else 0
        )
        return "\n".join(
            [
                r["name"]
                + " • "
                + MODES[r["mode"]]
                + " • "
                + r["status"]
                + f" • {r['pct']}% • {duration}s",
                r["source"],
                *([self.tr3(*FLOWS[r["mode"]])] if r["mode"] in FLOWS else []),
                *(
                    ["MP3 • " + str(c.get("track", ""))]
                    if r["mode"] == "mux301"
                    else []
                ),
                (
                    self.describe_cfg(c["settings"])
                    if c.get("settings")
                    else c.get("options", {}).get("voice", "")
                ),
                r["note"],
                r["output"],
            ]
            + [
                time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(at)) + "  " + msg
                for at, msg in self.db.history(r["id"])
            ]
        )

    def details(self):
        i = self.chosen()["id"]
        d = QDialog(self)
        d.resize(750, 460)
        d.setWindowTitle("Project • Details")
        b = QPlainTextEdit()
        b.setReadOnly(True)
        QVBoxLayout(d).addWidget(b)

        def update():
            r = self.db.get(i)
            if r:
                b.setPlainText(self.text(r))

        timer = QTimer(d)
        timer.timeout.connect(update)
        timer.start(1500)
        update()
        d.exec()
        timer.stop()
        d.deleteLater()

    def report(self):
        path = QFileDialog.getSaveFileName(
            self, "Report", "Queue_report.txt", "TXT (*.txt)"
        )[0]
        if path:
            atomic(path, "\n\n".join(self.text(r) for r in self.db.all()))

    def summary30(self):
        rows = self.db.all()
        self.notice = (
            self.tr3("Kết thúc lượt FIFO", "FIFO finished")
            + f"   •   {sum(r['status']=='done' for r in rows)}/{len(rows)}   •   {sum(r['status']=='error' for r in rows)} "
            + self.tr3("lỗi", "failed")
            + self.total_time()
        )
        if self.settings.value("report", True, type=bool):
            try:
                atomic(
                    ROOT / "Queue_report.txt", "\n\n".join(
                        [self.notice, *(self.text(r) for r in rows)]
                    )
                )
            except (ValueError, KeyError, OSError):
                self.notice += " • Chưa lưu được báo cáo"

    def stop_after(self):
        self.active = False

    def signal(self, cmd):
        if self.current:
            self.db.change(self.current, command=cmd)

    def pause(self):
        self.active = False
        self.signal("pause")

    def cancel_job(self):
        r = self.chosen()
        if r["status"] in ("cancelled", "done"):
            return
        if self.ask("Hủy lượt FIFO này? Dữ liệu dự án vẫn được giữ."):
            if r["id"] == self.current:
                self.signal("cancel")
            else:
                self.db.change(r["id"], status="cancelled")
            self.refresh()

    def resume(self):
        jobs = [r for r in self.selected() if r["status"] in ("paused", "error")] or [
            r for r in self.db.all() if r["status"] == "paused"
        ]
        for r in jobs:
            if r["status"] in ("paused", "error"):
                self.db.change(r["id"], status="waiting")
        self.run_fifo()

    def retry(self):
        for r in self.db.all():
            if r["status"] == "error":
                self.db.change(r["id"], status="waiting")
        self.run_fifo()

    def run_fifo(self, prefer=None):
        if not self.singleton:
            return
        if self.current:
            self.active = True
            self.once = False
            return
        if self.editor:
            self.editor.raise_()
            return self.alert("Lưu và trở về Dashboard trước khi chạy.")
        self.notice = ""
        self.active = True
        self.once = bool(prefer)
        self.advance(prefer)

    def advance(self, prefer=None):
        if not self.active or self.current:
            return
        if self.editor:
            waiting = next((r for r in self.db.all() if r["status"] == "waiting"), None)
            if self.editor.worker or (
                waiting
                and (
                    (self.editor.edit and self.editor.edit["id"] == waiting["id"])
                    or waiting["source"]
                    in (
                        str(self.editor.workspace.home),
                        str(self.editor.book.home),
                        str(self.editor.workspace.portable),
                    )
                )
            ):
                self.notice = "FIFO • Chờ đóng cửa sổ đang chỉnh dự án"
                return QTimer.singleShot(1000, self.advance)
        if shutil.disk_usage(ROOT).free < 128 * 1024**2:
            self.active = False
            self.notice = "Ổ đĩa đầy • Pause"
            return
        i = self.db.claim(prefer)
        if not i:
            self.summary30()
            self.active = False
            self.refresh()
            return
        self.current = i
        self.notice = ""
        p = self.proc = QProcess(self)
        p.setProgram(sys.executable)
        p.setArguments(
            ([] if getattr(sys, "frozen", False) else [str(INSTALL / "main.py")])
            + ["--fifo3", i]
        )
        p.setStandardOutputFile(QProcess.nullDevice())
        p.setStandardErrorFile(str(ROOT / "worker.log"))
        p.finished.connect(lambda code, *_: self.finished(i, code))
        p.errorOccurred.connect(
            lambda error: (
                self.finished(i, -1) if error == QProcess.FailedToStart else None
            )
        )
        p.start()
        self.refresh()

    def finished(self, i, code):
        if i != self.current:
            return
        r = self.db.get(i)
        if r and r["status"] == "running":
            self.db.change(
                i,
                status="error",
                ended=time.time(),
                note=f"Worker bị ngắt • exit {code} • " + r["note"],
            )
        if self.once or (
            r
            and any(
                x in r["note"].casefold()
                for x in ("ổ đĩa đã đầy", "không đủ dung lượng", "no space left")
            )
        ):
            self.active = False
        if (
            r
            and self.db.get(i)["status"] == "error"
            and not self.settings.value("continue", True, type=bool)
        ):
            self.active = False
        if not self.active:
            self.summary30()
        self.current = None
        if r and r["status"] == "paused" and r["note"].startswith("Chờ bạn chọn") and not self.quitting:
            # Non-modal so the next unrelated project can run.
            box = QMessageBox(self)
            box.setAttribute(Qt.WA_DeleteOnClose)
            box.setWindowTitle(self.tr3("Queue • Chờ bạn chọn", "Queue • Needs input"))
            box.setTextFormat(Qt.PlainText)
            box.setText(r["name"] + "\n" + r["note"])
            edit = box.addButton(self.tr3("Mở chỉnh sửa", "Edit project"), QMessageBox.AcceptRole)
            box.addButton(self.tr3("Để sau", "Later"), QMessageBox.RejectRole)
            def respond(button):
                item = self.db.get(i)
                if button == edit and item and item["status"] == "paused" and not self.editor:
                    self.refresh(i)
                    self.edit()
            box.buttonClicked.connect(respond)
            box.show()
        self.proc.deleteLater()
        self.proc = None
        self.refresh()
        if self.quitting:
            QTimer.singleShot(0, self.close)
        elif self.active:
            QTimer.singleShot(200, self.advance)

    def closeEvent(self, e):
        if self.editor and not self.editor.close():
            return e.ignore()
        if self.current:
            self.quitting = True
            self.pause()
            return e.ignore()
        self.active = False
        self.timer.stop()
        self.lock.unlock()
        self.db.con.close()
        e.accept()
