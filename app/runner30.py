"""One Qt process per job. No interactive prompts or automatic paid approvals."""

import json, sys, time, shutil
from pathlib import Path
from PySide6.QtCore import QTimer, QLockFile
from PySide6.QtWidgets import QApplication, QDialog
from core.queue30 import Store, ROOT, signature, encode
from core.feedback14 import clean
from config.settings import digest
from .main_window import EditorWindow
from . import process15


class NeedsInput(ValueError):
    """An actionable decision, not a failed render."""


class Runner(EditorWindow):
    background30 = queue_managed = True

    def __init__(self):
        self.i = sys.argv[sys.argv.index("--fifo3") + 1]
        self.db = Store()
        self.lease = QLockFile(str(ROOT / "runner.lock"))
        if not self.lease.tryLock(0):
            raise RuntimeError("FIFO busy")
        self.item = self.db.get(self.i)
        if not self.item or self.item["status"] != "running":
            raise ValueError("Invalid job")
        self.cfg = json.loads(self.item["config"])
        self.route301 = self.item["mode"]
        self.mode = {"dub310":"mp4","full301": "auto", "review301": "review", "mux301": "export"}.get(
            self.route301, self.route301
        )
        self.error30 = self.result30 = ""
        self.phase = "init"
        self.command = ""
        super().__init__()
        self.pulse = QTimer(self)
        self.pulse.timeout.connect(self.poll)
        self.last_update = 0

    def show(self):
        QApplication.instance().setQuitOnLastWindowClosed(False)
        self.pulse.start(160)

    def alert(self, e):
        self.error30 = clean(e)

    def info(self, msg):
        self.status.setText(str(msg))

    def ask(self, msg):
        if msg.endswith("Mở thư mục trên máy?"):
            return False
        if "Tiếp tục •" in msg and "lượt tạo" in msg:
            return True
        if msg.startswith(("Thay bảng hiện tại", "Quét lại video")) and self.cfg.get(
            "overwrite"
        ):
            return True
        self.error30 = "Cần xác nhận trong Edit • " + clean(msg)
        return False

    def journal30(self, p):
        if p:
            self.db.change(self.i, marker=p.name)
            self.item["marker"] = p.name

    def poll(self):
        try:
            self.step()
        except NeedsInput as e:
            self.end("paused", "Chờ bạn chọn • " + str(e))
        except Exception as e:
            self.error30 = clean(e)
            if self.worker:
                self.cancel()
            else:
                self.end("error", self.error30)

    def step(self):
        now = time.time()
        dialog = QApplication.activeModalWidget()
        if isinstance(dialog, QDialog):
            self.error30 = "Cần xác nhận • " + dialog.windowTitle()
            dialog.reject()
            return
        item = self.db.get(self.i)
        if item["command"] and not self.command:
            self.command = item["command"]
            if self.worker:
                self.cancel()
        if self.worker:
            if now - self.last_update > 0.65:
                self.last_update = now
                pct = max(0, self.bar.value()) if self.phase == "work" else 0
                if self.mode == "auto" and self.phase == "work":
                    pct = (
                        50 + pct // 2
                        if self.item["marker"] == "voice_pending.json"
                        or getattr(self, "pending_voice", None)
                        or self.result30
                        else pct // 2
                    )
                self.db.change(
                    self.i,
                    pct=min(pct, 99),
                    note=clean(self.status.text() + " • " + self.clock.text()),
                    heartbeat=now,
                )
            return
        if (
            self.phase == "work"
            and self.mode == "book"
            and self.book.last_output
            and not self.issue
        ):
            self.result30 = str(self.book.last_output)
        if self.command and not self.result30:
            return self.end(
                "cancelled" if self.command == "cancel" else "paused",
                "Đã dừng • giữ dữ liệu",
            )
        if self.error30:
            return self.end("error", self.error30)
        if self.phase == "init":
            path = Path(item["source"])
            if not path.exists():
                raise ValueError("Thiếu nguồn • " + str(path))
            if self.mode == "book":
                self.book.open_project(path)
                if self.cfg["text"] != digest(self.book.rows()):
                    raise ValueError("Sách đã đổi • Edit để lưu lại")
                self.book.restore_options(self.cfg["options"])
                self.phase = "work"
                self.book.start(resuming=True)
            else:
                if (
                    self.cfg.get("sig")
                    and signature(self.cfg["video"]) != self.cfg["sig"]
                ):
                    raise ValueError("Video đã thay đổi • kiểm tra lại nguồn")
                if self.cfg.get("batch"):
                    home = ROOT.parent / "Projects" / self.cfg["batch"]
                    if home.parent != ROOT.parent / "Projects":
                        raise ValueError("Invalid project")
                    if (home / "project.json").is_file():
                        path = home
                    else:
                        self.batch_home = home
                self.phase = "load"
                if self.mode in ("auto", "mp4", "export", "voice"):
                    out = Path(self.cfg.get("settings", {}).get("folder", str(ROOT)))
                    if (
                        out.is_absolute()
                        and out.anchor
                        and Path(out.anchor).exists()
                        and shutil.disk_usage(out.anchor).free < 128 * 1024**2
                    ):
                        raise ValueError("Không đủ dung lượng ổ xuất")
                self.load(str(path))
        elif self.phase == "load":
            if not self.video:
                raise ValueError("Không mở được video")
            self.start_work()
        else:
            if self.mode == "book":
                self.result30 = str(self.book.last_output or "")
                if not self.result30 or not Path(self.result30).is_file():
                    raise ValueError("Chưa có file sách")
            else:
                if not self.workspace.flush(True):
                    raise ValueError(self.status.text())
                if not self.result30:
                    if self.mode in ("mp4", "export") or (
                        self.mode == "auto"
                        and (
                            self.route301 == "full301" or self.options.state()["render"]
                        )
                    ):
                        raise ValueError("MP4 chưa hoàn tất")
                    if self.mode == "voice":
                        self.result30 = str(self.output.tracks.currentData() or "")
                        if not Path(self.result30).is_file():
                            raise ValueError("Chưa lưu được bản giọng MP3")
                    if not self.result30:
                        self.result30 = str(self.workspace.home)
            return self.end("done", self.status.text())
        if not self.worker:
            raise ValueError(self.error30 or "Chưa bắt đầu • " + self.status.text())

    def start_work(self):
        c = self.cfg
        if c.get("settings"):
            self.workspace.apply(c["settings"])
        self.output.name.setText(self.item["name"])
        if self.route301 in ("translate310","dub310"):
            from core.transcript310 import identity
            from .translate_dialog import start
            rows=self.editor.rows()
            render=self.route301=="dub310"
            if not rows or identity(rows)!=c.get("translated310",c.get("original310")):
                raise NeedsInput("Transcript đã đổi • Edit → Save to Queue")
            if render:
                if self.studio.language.currentIndex()!=int(c["translation310"]["dest"]=="Anh"):
                    raise NeedsInput("Kiểm tra ngôn ngữ giọng AI")
                if self.studio.backend.currentText() in ("Google","Azure"):raise NeedsInput("Chọn giọng offline hoặc Edge TTS.")
                self.studio.ready310()
                self.route301="mp4"
            if not c.get("translated310"):
                if c["translation310"]["idx"]==0:
                    from core.google_modes import translation_credential
                    if not translation_credential():raise NeedsInput("Google Cloud • Lưu khóa")
                self.phase="work"
                start(self,c["translation310"],True,render)
                return
            c["text"]=digest(rows)
        if self.route301 == "mp4":
            if c.get("settings", {}).get("tts", {}).get("backend") in ("Azure", "Google"):
                raise NeedsInput("Giọng có phí • Edit → Giọng AI → chọn giọng offline hoặc chạy thủ công để xác nhận chi phí.")
            rows = self.editor.rows()
            if not rows:
                raise NeedsInput("Chưa có transcript • Edit → Biên tập → Nhập TXT/SRT → Save to Queue")
            if c.get("text") and digest(rows) != c["text"]:
                raise NeedsInput("Transcript đã đổi • Edit → Save to Queue để dùng bản hiện tại")
            self.status.setText(f"Dùng transcript có sẵn • {len(rows)} dòng • Tạo MP3 và MP4")
        if self.route301 == "mux301":
            track = Path(c.get("track") or "")
            if not track.is_file() or signature(track) != c.get("track_sig"):
                raise NeedsInput("MP3 đã đổi hoặc bị di chuyển • Edit để chọn lại MP3")
            if (
                not c.get("standalone301")
                and not track.with_suffix(".timing.json").is_file()
            ):
                raise NeedsInput("Thiếu .timing.json • Edit để kiểm tra bản giọng")
        if c.get("track") and self.mode != "mp4":
            self.output.refresh_tracks(c["track"])
        if self.mode == "export" and self.output.tracks.currentData() != c.get("track"):
            raise ValueError("Bản đọc đã đổi")
        self.phase = "work"
        p = self.item["marker"] or c.get("pending")
        if p:
            records = {a.name: (a, b) for a, b in process15.records(self)}
            if p not in records:
                raise NeedsInput("Không tìm thấy checkpoint • Edit để kiểm tra")
            a, b = records[p]
            if self.route301 == "mp4" and (b["mode"] != "mp4" or b.get("rows") != rows):
                raise NeedsInput("Checkpoint khác transcript • Edit → Save to Queue để dùng bảng hiện tại")
            if self.route301 == "mux301" and (
                b["mode"] != "export" or b.get("track") != c["track"]
            ):
                raise ValueError(
                    "Bản giọng của lượt đang dở đã đổi • Edit để chọn lại MP3"
                )
            if b["mode"] not in (
                "auto",
                "ocr",
                "voice",
                "mp4",
                "auto_voice",
                "export",
                "process",
            ):
                raise ValueError("Tiếp tục bước này trong Edit")
            if b["mode"] in process15.VOICE and b.get("cfg", {}).get("backend") in (
                "Azure",
                "Google",
            ):
                raise NeedsInput("Tiếp tục thủ công trong Edit để xác nhận chi phí.")
            process15.resume(self, a)
            return
        if self.route301 != "mp4" and c.get("text") and digest(self.editor.rows()) != c["text"]:
            raise NeedsInput("Transcript đã đổi • Edit để cập nhật")
        if self.mode in ("auto", "review", "ocr") and self.editor.table.rowCount():
            from .workspace import put

            put(
                self.workspace.home / "History" / ("before-queue-" + self.i + ".json"),
                dict(rows=self.editor.rows()),
            )
        if self.route301 == "review":
            self.options.checks["render"].setChecked(False)
            self.options.checks["ai"].setChecked(True)
        if self.mode == "ocr":
            self.ocr.go(False)
        elif self.mode in ("review", "auto"):
            self.auto_process()
        elif self.mode == "export":
            self.export("mp4")
        elif self.mode in ("voice", "mp4"):
            self.generate(False, direct_mp4=self.mode == "mp4")
        else:
            raise ValueError("Chọn checkpoint còn hiệu lực")

    def end(self, status, msg):
        if status == "error" and self.error30.startswith("Cần xác nhận"):
            status, msg = "paused", "Chờ bạn chọn • " + self.error30
        if status == "done" and getattr(self, "mix_notice", ""):
            msg = self.mix_notice + " • " + msg
        if status == "done" and getattr(self, "timing_notice", ""):
            msg = self.timing_notice + " • " + msg
        self.pulse.stop()
        self.workspace.watch.stop()
        self.workspace.delay.stop()
        self.db.change(
            self.i,
            status=status,
            marker="" if status == "done" else self.db.get(self.i)["marker"],
            note=clean(msg),
            ended=time.time(),
            output=self.result30,
            pct=100 if status == "done" else self.db.get(self.i)["pct"],
            command="",
        )
        self.player.shutdown()
        self.book.release()
        QApplication.instance().quit()
