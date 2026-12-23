from core import health, narration
from core.auto_timing import align, summary
from .widgets import *
from .import_video_tab import Import, Player
from .subtitle_ocr_tab import Ocr
from .subtitle_editor_tab import Editor
from .voice_studio_tab import Studio
from .audio_mixer_tab import Mixer
from .export_tab import Export
from core.video_reader import Job, Cancelled, probe
from core.subtitle_manager import save, validate, stamp
from core.audio_mixer import mix
from core.export_names import film_from_window, available_file
from core.video_exporter import export, check_name
from tts.tts_cache import plan
from tts.voice_manager import generate
from config.settings import TITLE
import logging, time, json, tempfile, uuid


class Worker(QThread):
    progress = Signal(float, str)
    image = Signal(object, float, str)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.job = Job(self.update)
        self.job.preview = self.image.emit
        self.result = self.error = None
        self.last = 0
        self.step = ""
        self.fraction = None

    def update(self, f, msg):
        self.step = msg
        self.fraction = max(0,min(100,round(f*100)))
        if (
            time.monotonic() - self.last > 0.15
            or f == 1
            or msg.startswith(("AI đang duyệt", "Đang nạp Qwen3"))
        ):
            self.progress.emit(float(f), msg)
            self.last = time.monotonic()

    def run(self):
        try:
            while True:
                try:
                    self.result = self.fn(self.job)
                    break
                except Exception as exc:
                    if not getattr(self.job,"allow_retry",False) or not getattr(self,"restartable",False):raise
                    self.job.report=self.update
                    if not self.job.wait_retry(exc,(self.fraction or 0)/100,self.step.split(" • ")[0] or "Xử lý"):raise
                    self.job.process=None
        except Exception as e:
            self.error = e
            logging.error("Tác vụ: %s @ %s", type(e).__name__, feedback14.where(e.__traceback__))


from . import resume13, process15, project16
from core import feedback14

class Window(QMainWindow):
    def resume_voice(self):
        resume13.resume(self)

    def __init__(self):
        super().__init__()
        from .ai_setup import restore, open_setup

        restore()
        self.download_ai = btn("Tải AI", lambda: open_setup(self, True))
        self.install_ai = btn("Cài AI", lambda: open_setup(self, False))
        self.generated_files = {}
        self.setWindowTitle(TITLE + "  •  3.1.10")
        self.resize(1330, 805)
        self.setAcceptDrops(True)
        self.local_lock=None
        self.worker = self.video = None
        self.retry_keys = set()
        self.closing = False
        self.stats = dict(
            cached=0, generated=0, requests=0, failed=0, retried=0, charges=0.0
        )
        self.listen = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.listen.setAudioOutput(self.audio)
        self.listen.errorOccurred.connect(
            lambda *_: self.status.setText("Không phát được âm thanh xem trước.")
        )
        self.tmp = tempfile.TemporaryDirectory()
        base = QWidget()
        self.setCentralWidget(base)
        layout = QVBoxLayout(base)
        layout.setContentsMargins(18, 16, 18, 16)
        header = label(TITLE)
        header.setObjectName("brand")
        row(
            layout,
            header,
            btn("Mở video", self.choose),
            self.download_ai,
            self.install_ai,
        )
        content = QHBoxLayout()
        layout.addLayout(content, 1)
        self.player = Player(self)
        content.addWidget(self.player, 4)
        self.tabs = QTabWidget()
        self.tabs.setMinimumWidth(610)
        content.addWidget(self.tabs, 7)
        self.importer = Import(self)
        self.ocr = Ocr(self)
        self.editor = Editor(self)
        self.studio = Studio(self)
        self.mixer = Mixer(self)
        self.output = Export(self)
        for name, page in zip(
            ["Video", "Đọc chữ", "Biên tập", "Giọng AI", "Trộn âm", "Xuất"],
            [
                self.importer,
                self.ocr,
                self.editor,
                self.studio,
                self.mixer,
                self.output,
            ],
        ):
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(page)
            self.tabs.addTab(scroll, name)
        self.status = label(health.warning() or "Sẵn sàng • Chọn một video để bắt đầu")
        self.bar = QProgressBar()
        self.bar.setValue(0)
        self.stop = btn("Hủy", self.cancel)
        self.stop.setEnabled(False)
        self.clock = label("")
        self.clock.setStyleSheet("color: #92caff")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.details = btn("Xem chi tiết", lambda: self.show_issue(self.issue))
        self.issue = ""
        self.details.hide()
        self.status.setTextInteractionFlags(Qt.TextSelectableByMouse)
        row(layout, self.status, self.details, self.clock)
        self.stop.hide()
        process15.install(self)
        self.retry_now=btn("Thử ngay",lambda:self.worker.job.retry_now.set() if self.worker else None)
        self.retry_now.hide()
        self.book_retry=btn("Tiếp tục đọc",lambda:self.book.start(resuming=True),True)
        self.book_cancel=btn("Hủy lượt đọc",lambda:self.book.cancel_active())
        self.book_cancel.setObjectName("wipe")
        self.book_retry.hide()
        self.book_cancel.hide()
        row(layout, self.bar, self.queue, self.resume_button, self.stop, self.discard_button,self.retry_now,self.book_retry,self.book_cancel)
        import sys

        from . import defaults

        from .studio21 import install

        install(self)
        from .tools229 import install as tools_install
        tools_install(self)
        project16.install(self)
        from . import property_tab
        property_tab.install(self)
        from . import book_tab, auto27
        book_tab.install(self)
        auto27.install(self)
        self.workspace.factory = self.workspace.snapshot()
        defaults.restore(self)
        self.workspace.start()
        self.book.initialize()
        from .appearance28 import Appearance
        from .dictionary30 import Wheel
        self.appearance=Appearance(self)
        self.wheel_guard=Wheel(self)
        QApplication.instance().installEventFilter(self.wheel_guard)
        process15.refresh(self)
        if "--setup-ai" in sys.argv or "--setup-qwen" in sys.argv:
            QTimer.singleShot(200, self.editor.local_ai)

    def ask(self, msg):
        return (
            QMessageBox.question(
                self, TITLE, msg, QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            == QMessageBox.Yes
        )

    def info(self, msg):
        QMessageBox.information(self, TITLE, str(msg))

    def show_issue(self, text):
        box = QMessageBox(self)
        box.setWindowTitle(TITLE)
        box.setIcon(QMessageBox.Information if text.startswith("Đã dừng") else QMessageBox.Warning)
        box.setTextFormat(Qt.PlainText)
        box.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
        box.setText(text)
        copy = box.addButton("Sao chép thông báo", QMessageBox.ActionRole)
        box.addButton("Đóng", QMessageBox.AcceptRole)
        box.exec()
        if box.clickedButton() == copy:
            QApplication.clipboard().setText(text)

    def alert(self, e):
        self.show_issue(e if isinstance(e,str) else feedback14.reason(e))

    def require(self):
        if not self.video:
            raise ValueError("Hãy chọn video trước.")
        return self.video

    def now(self):
        return self.player.seek.value() / 1000

    def dragEnterEvent(self, e):
        if not self.worker and e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        if not self.worker:
            self.load(e.mimeData().urls()[0].toLocalFile())

    def choose(self):
        if self.worker:
            return
        p = QFileDialog.getOpenFileName(
            self,
            "Chọn video",
            str(Path(self.workspace.last).parent),
            "Video (*.mp4 *.mkv *.mov *.avi *.m4v *.webm)",
        )[0]
        if p:
            self.load(p)

    def load(self, path, data=None, *, created=False):
        if self.worker:
            return
        from core import portable16 as pack, projects25
        path = Path(path).resolve()
        root = pack.folder_of(path)
        local = projects25.local_ref(self.workspace.root, path) if not root else None
        if local:
            path = Path(local[1]["path"])
            data = None
        if path.is_dir() and not root:
            raise ValueError("Chọn thư mục dự án trong Projects hoặc có VideoDubber.project.json.")
        if not root and not path.is_file():
            raise ValueError("Không tìm thấy video nguồn • " + str(path) + "\nDữ liệu dự án vẫn được giữ nguyên.")
        if root:data=None
        if not created and self.editor.table.rowCount() and not self.ask(
            "Mở video khác sẽ thay bảng phụ đề. Tiếp tục?"
        ):
            return

        if not self.workspace.flush(True):
            return

        project_lock=project16.prepare(self,root)
        from_trim = self.tabs.currentIndex()==10
        def done(v):
            home = getattr(self,"batch_home",None)
            if home is not None:
                from .workspace import put
                if home.exists():
                    raise ValueError("Thư mục batch đã tồn tại. Mở lại bằng Edit.")
                self.batch_home=None
                home.mkdir(parents=True)
                put(home/"project.json",dict(video=v))
            elif not root:
                home = projects25.local_home(self.workspace.root, v, local[0] if local else None)
            if home and getattr(self,"queue_managed",False):
                if not self.local_lock or home!=self.workspace.home:
                    lock=project16.prepare(self,home)
                    if self.local_lock:self.local_lock.unlock()
                    self.local_lock=lock
            if getattr(self,"queue_managed",False):
                import shutil
                base=home if home else root/pack.STATE
                metadata=base/"project.json"
                backup=base/"project.before-3.0.0.json"
                if metadata.is_file() and not backup.exists() and not backup.is_symlink() and metadata.stat().st_size>256:
                    shutil.copy2(metadata,backup)
            self.deep_last = None
            from core.watermark import checked

            v["masks"] = checked(v.get("masks",[]) if root else (data or {}).get("video", {}).get("masks", []))
            if self.project_lock and self.project_lock is not project_lock:self.project_lock.unlock()
            self.project_lock=project_lock
            project16.display(self,root)
            self.generated_files = {}
            self.video = v
            store.protect(v["path"])
            self.cutter.reset()
            self.player.view.masks = v["masks"]
            self.importer.mark.setChecked(False)
            self.importer.mask_status()
            self.output.delogo.setChecked(
                bool(v["masks"] and (data or {}).get("delogo"))
            )
            self.player.load(v)
            self.output.name.setText(Path(v["path"]).stem)
            self.output.last = None
            self.output.fast.setChecked((data or {}).get("fast_export", False))
            self.output.restore_mp4_mode(data or {})
            self.importer.set_roi((0, 0.75, 1, 1), False)
            self.editor.names = (data or {}).get("glossary", "")
            self.editor.fill([])
            self.ocr.reset_video(v)
            self.ocr.intro.setText((data or {}).get("skip_intro", ""))
            self.ocr.outro.setText((data or {}).get("skip_outro", ""))
            self.editor.extend.setChecked((data or {}).get("extend_last", True))
            self.tabs.setCurrentIndex(0)
            if data:
                self.importer.set_roi(data["roi"], data.get("roi_confirmed", True))
                self.ocr.conf.setValue(data["threshold"])
                self.ocr.fps.setCurrentText(
                    "1 lần / 1 giây" if str(data["fps"]) == "1" else str(data["fps"])
                )
                self.ocr.remember_rate()
                self.ocr.merge.setChecked(data.get("merge", True))
                self.ocr.engine.setCurrentText(data["engine"])
                self.studio.restore(data["tts"])
                self.mixer.restore(data["mix"])
                self.output.quality.setCurrentIndex(data.get("quality", 0))
                self.show_rows(data["rows"])
            self.workspace.switch(v, data, home)
            from core.transcript310 import banner
            self.editor.last310={}
            banner(self,self.editor.rows())
            if root:
                project16.display(self,root)
            if not self.workspace.flush(True):
                raise ValueError("Đã mở dự án nhưng chưa lưu được • " + str(self.workspace.home))
            self.status.setText("Đã lưu dự án • " + str(self.workspace.portable or self.workspace.home))
            process15.refresh(self)
            if self.catalog:self.status.setText("Đã tìm thấy lượt đang dở • Chọn lượt rồi bấm Tiếp tục")
            if from_trim:self.tabs.setCurrentIndex(10)

        def read_video(j):
            if root:
                return project16.load_film(root, j)
            v = probe(path, j)
            if local and not projects25.same(v, local[1]):
                raise ValueError("Video nguồn đã thay đổi. Dữ liệu dự án được giữ nguyên. Mở video mới để tạo dự án khác.")
            return v
        self.run(read_video, done, no_retry=bool(root or local), preparation=True)

    def show_rows(self, rows):
        self.editor.fill(rows)
        self.tabs.setCurrentIndex(2)
        self.status.setText(f"{len(rows)} dòng • Kiểm tra trước khi tạo giọng")

    def project(self):
        return dict(
            video=self.require(),
            selected_track=self.output.tracks.currentData(),
            roi=self.player.view.roi,
            roi_confirmed=self.player.view.confirmed,
            threshold=self.ocr.conf.value(),
            glossary=self.editor.names,
            extend_last=self.editor.extend.isChecked(),
            engine=self.ocr.engine.currentText(),
            fps=self.ocr.fps.currentText(),
            skip_intro=self.ocr.intro.text(),
            skip_outro=self.ocr.outro.text(),
            merge=self.ocr.merge.isChecked(),
            tts=self.studio.cfg(),
            mix=self.mixer.cfg(),
            fast_export=self.output.fast.isChecked(), quick_mp4=self.output.mp4_mode.currentIndex()==1,
            quick_original_pct=self.output.quick_original_pct.value(),
            delogo=self.output.delogo.isChecked(),
            quality=self.output.quality.currentIndex(),
        )

    def save(self):
        if self.worker:
            return
        meta = self.project()
        meta.update(settings=self.workspace.snapshot(), source=self.lab.raw())
        p = QFileDialog.getSaveFileName(
            self, "Lưu dự án", str(available_file(Path(self.output.path.text()) / (film_from_window(self) + "_project.json"))), "JSON (*.json)"
        )[0]
        if p and p.lower().endswith(".json"):
            store.fresh(p)
            save(p, self.editor.rows(), **meta)
            store.remember(p)
            self.status.setText("Đã lưu dự án")

    def reopen(self):
        if self.worker:
            return
        from core import projects25
        p = QFileDialog.getOpenFileName(self, "Mở dự án", str(projects25.directory(self.workspace.root)), "*.json")[0]
        if p:
            from core.portable16 import folder_of
            if folder_of(Path(p)) or projects25.local_ref(self.workspace.root, Path(p)):
                return self.load(p)
            data = json.loads(Path(p).read_text("utf8"))
            if data.get("transcript") == "transcript.json" or data.get("transcript","").endswith("_transcript.txt"):
                data = None
                import json as js

                path = js.loads(Path(p).read_text("utf8"))["video"]["path"]
            else:
                path = data["video"]["path"]
            if not Path(path).is_file():
                path = QFileDialog.getOpenFileName(
                    self,
                    "Chọn lại video gốc",
                    "",
                    "Video (*.mp4 *.mkv *.mov *.avi *.m4v *.webm)",
                )[0]
            if path:
                self.load(path, data)

    def run(self, fn, done, *, stage=None, args=None, no_retry=False, book_backend=None, preparation=False):
        if self.worker:
            return
        if getattr(self, "dashboard_busy", lambda: False)() and not preparation:
            self.info("FIFO đang chạy. Bạn có thể chuẩn bị dự án, thanh lọc cục bộ và chọn Add to Queue để chạy AI sau.")
            return
        path=getattr(self,"pending_voice",None)
        if stage:
            path=process15.begin(self,stage,args or {})
        worker=Worker(fn)
        worker.no_retry=no_retry
        worker.job.retry_limit=int(self.storage.retry.value()) if hasattr(self,"storage") else 3
        worker.restartable=bool(path or book_backend)
        worker.job.allow_retry=(book_backend or self.studio.backend.currentText()) not in ("Azure","Google") and stage not in ("gpt","lab","translate")
        process15.running(self,worker,path)
        self.player.pause()
        self.listen.stop()
        from .property_tab import lock_tabs
        lock_tabs(self, True)
        for b in self.project_actions:b.setEnabled(False)
        self.player.setEnabled(False)
        self.stop.setEnabled(True)
        self.stop.show()
        self.details.hide()
        self.issue = ""
        self.status.setText("Đang xử lý…")
        self.bar.setRange(0, 0)
        self.ai_start = None
        self.stage = None
        self.begin = time.monotonic()
        self.download_ai.setEnabled(False)
        self.install_ai.setEnabled(False)
        self.deadline = None
        self.tick()
        self.timer.start(1000)
        self.done = done
        self.worker = worker
        if hasattr(self,"journal30"): self.journal30(path)
        self.book.bottom()
        worker.job.legacy_scan=stage=="ocr" and not self.restarting
        self.worker.job.vietcheck = self.editor.vietcheck.isChecked()
        self.worker.job.review_batch = int(self.editor.batch.currentText())
        self.worker.job.generated_files = self.generated_files
        self.worker.progress.connect(self.progress)
        self.worker.image.connect(self.ocr.show_crop)
        self.worker.finished.connect(self.finish)
        self.worker.start()

    def tick(self):
        now = time.monotonic()
        eta = "Đang ước tính…"
        if self.deadline is not None:
            eta = (
                ("Còn khoảng " + stamp(round(self.deadline - now))[:8])
                if self.deadline > now + 1
                else "Đang cập nhật dự kiến…"
            )
        self.clock.setText(
            "Đã chạy " + stamp(int(now - self.begin))[:8] + "   •   " + eta
        )

    def progress(self, f, msg):
        now = time.monotonic()
        self.retry_now.setVisible(bool(self.worker) and "Thử lại sau " in msg)
        self.status.setText(msg)
        self.bar.setRange(0, 100 if f or msg.startswith("AI đang duyệt") else 0)
        self.bar.setValue(round(f * 100))
        if msg.startswith("AI đang duyệt"):
            if self.ai_start is None:
                self.ai_start = (now, f)
            start, base = self.ai_start
        elif (
            "Ghép AAC" in msg
            or "Mã hóa lại H.264" in msg
            or msg.startswith(("Tải ", "Sao chép ", "Giải nén "))
        ):
            stage = msg.split(" • ")[0]
            if self.stage != stage:
                self.stage = stage
                self.stage_start = (now, f)
            start, base = self.stage_start
        else:
            start, base = self.begin, 0
        self.deadline = (
            now + (now - start) * (1 - f) / (f - base) if base < f < 1 else None
        )
        self.tick()

    def finish(self):
        self.timer.stop()
        self.download_ai.setEnabled(True)
        self.install_ai.setEnabled(True)
        self.clock.setText(
            "Thời gian xử lý " + stamp(round(time.monotonic() - self.begin))[:8]
        )
        w, self.worker = self.worker, None
        if getattr(w.job, "mix_notice", ""):
            self.mix_notice = w.job.mix_notice
        timing = self.timing_notice = getattr(w.job, "timing_notice", "")
        self.retry_now.hide()
        w.deleteLater()
        if w.error and getattr(w,"no_retry",False):self.done=None
        from .property_tab import lock_tabs
        lock_tabs(self, False)
        for b in self.project_actions:b.setEnabled(True)
        self.player.setEnabled(True)
        self.stop.setEnabled(False)
        self.stop.hide()
        self.bar.setRange(0, 100)
        self.bar.setValue((w.fraction or 0) if w.error else 100)
        pending = getattr(self,"pending_voice",None)
        self.status.setText("Hoàn tất")
        self.pending_voice=None
        discarded=self.discarding
        process15.finish(self,w)
        if getattr(w,"cancel_book",False) and w.error:discarded=True
        if w.error and not discarded:
            brief,self.issue = feedback14.report(
                w.error,w.step or getattr(w.job,"phase",""),w.fraction,
                self.clock.text(),pending and pending.is_file())
            self.status.setText(brief)
            self.details.show()
        s = self.stats
        self.studio.stats.setText(
            f"Đã tạo {s['generated']} ký tự • Đệm {s['cached']} • API {s['requests']} • Lỗi {s['failed']} • Thử lại {s['retried']} • ≈ USD {s['charges']:.5f}"
        )
        if w.error and w.record and not discarded:
            if not pending:
                self.issue+="\nĐã lưu lượt xử lý • bấm Tiếp tục"
                self.status.setText(self.status.text()+"\nĐã lưu lượt xử lý • bấm Tiếp tục")
        self.book.bottom()
        if getattr(w, "book_page", None):
            w.book_page.job_finished(w)
            if w.error and not discarded:
                self.issue += "\nĐã giữ âm thanh đọc sách • Mở tab Đọc sách và bấm Tiếp tục."
                self.status.setText(self.status.text()+" • Đã giữ tiến độ sách")
        if self.lab.doc and self.lab.isVisible():
            self.lab.refresh()
        if self.closing:
            self.close()
        elif discarded:
            return
        elif w.error:
            if not isinstance(w.error, Cancelled):
                self.alert(self.issue)
        else:
            try:
                done=self.done
                done(w.result)
                if timing and timing not in self.status.text():
                    self.status.setText(self.status.text() + "\n" + timing)
                if w.record and not getattr(w.job,"keep_pending",False):
                    if self.worker or self.workspace.flush(True):
                        process15.clear(w.record)
                process15.refresh(self)
            except Exception as exc:
                brief,self.issue = feedback14.report(exc,"Hoàn tất tác vụ",None,self.clock.text(),False)
                self.status.setText(brief)
                self.details.show()
                self.alert(self.issue)

    def cancel(self):
        if self.worker:
            self.worker.job.cancel()
            self.status.setText("Đang hủy…" if self.discarding else "Đang tạm dừng và lưu tiến độ…")
            self.discard_button.setEnabled(False)
            self.stop.setEnabled(False)

    def closeEvent(self, event):
        if hasattr(self, "book") and not self.book.flush() and not self.ask(
            "Chưa lưu được sách. Đóng ứng dụng?"):
            event.ignore()
            return
        if not self.workspace.flush(True) and not self.ask(
            "Chưa lưu được thay đổi. Đóng ứng dụng?"
        ):
            event.ignore()
            return
        if self.worker:
            self.closing = True
            self.cancel()
            event.ignore()
        else:
            from core.builtin_qwen import release

            from core.ai_storage import stop

            self.workspace.busy=True
            self.workspace.watch.stop()
            self.workspace.delay.stop()
            stop()
            release()
            self.listen.setSource(QUrl())
            self.player.shutdown()
            self.tmp.cleanup()
            if self.local_lock:self.local_lock.unlock()
            if self.project_lock:self.project_lock.unlock()
            if hasattr(self,"book"):self.book.release()
            event.accept()

    def quote(self, single=False, prepared=None):
        v = self.require()
        self.studio.ready310(interactive=not getattr(self,"background30",False))
        rows = self.editor.rows()
        if single:
            rows = [rows[self.editor.index()]]
        validate(rows, v["duration"], None if getattr(self, "route301", "") == "mp4" else self.ocr.conf.value())
        cfg = self.studio.cfg()
        if prepared and prepared[0] == rows and prepared[1] == cfg:
            tasks,q = prepared[2]
        else:
            tasks, q = plan(rows, cfg,self.workspace.voice_dir())
        price = (
            "chưa đặt đơn giá"
            if cfg["backend"] in ("Azure", "Google") and not cfg["price"]
            else f"≈ USD {q['usd']:.6f}"
        )
        self.studio.cost.setText(
            f"{cfg['backend']} • {q['chars']} ký tự mới • {q['cached']} ký tự đệm • {q['requests']} lượt tạo • {price}"
        )
        return rows, cfg, tasks, q

    def estimate(self):
        self.quote()

    def play(self, path):
        self.player.pause()
        self.listen.setSource(QUrl.fromLocalFile(str(path)))
        self.listen.play()

    def check_mix(self, mp4=True):
        # Optional MDX is resolved on the worker, never change stored preferences.
        return True

    def generate(self, single, force=False, *, direct_mp4=False, prepared=None, auto_voice=False, delivery=None):
        if getattr(self,"dashboard_busy",lambda:False)():
            self.info("FIFO đang chạy. Bạn có thể chuẩn bị dự án, thanh lọc cục bộ và chọn Add to Queue để chạy AI sau.")
            return
        if direct_mp4 and not self.check_mix():return
        rows, cfg, tasks, q = self.quote(single,prepared)
        start = time.monotonic()
        if not single:
            video = self.require()
            out = Path(self.output.path.text())
            if not out.is_absolute():
                raise ValueError("Chọn thư mục xuất hợp lệ.")
            name = check_name(self.output.name.text().strip(), "mp4")
            info = self.report_settings("Tạo thẳng MP4", start) if direct_mp4 else None
        if force:
            if cfg["backend"] not in ("Piper", "VieNeu-TTS"):
                raise ValueError("Chọn Piper để tạo lại ngoại tuyến.")
            q["chars"] = len(tasks[0][1])
        secret = self.studio.secret()
        if not self.options.allow(cfg):
            return
        if cfg["backend"] in ("Azure", "Google") and q["chars"]:
            if not cfg["price"]:
                self.tabs.setCurrentIndex(3)
                raise ValueError("Nhập giá USD cho một triệu ký tự trước khi gửi.")
            if not self.ask(
                self.studio.cost.text()
                + "\nGửi các câu chưa lưu đến dịch vụ tính phí? Chi phí thực có thể khác."
            ):
                return

        opts = self.timing_options(cfg)
        seconds = self.video["duration"]
        existing_transcript = direct_mp4 and getattr(self, "route301", "") == "mp4"

        def action(j):
            j.audio_language="en" if cfg.get("native_en") else "vi"
            j.existing_transcript = existing_transcript
            if not single:
                narration.setup(j, rows, cfg, out, name, info)
            report = j.report
            if not single:
                report(0, "Tạo giọng AI")
                j.report = lambda f, msg: report(0.55 * f, msg)
            j.regenerate = force
            old = self.stats["generated"]
            try:
                paths = generate(
                    tasks, secret, j, self.stats, q["chars"], self.retry_keys
                )
                if not single:
                    j.check()
                    report(0.55, "Căn thời gian giọng đọc")
                    j.report = lambda f, msg: report(0.55 + 0.05 * f, msg)
                    fitted, clips = align(rows, paths, seconds, opts, j)
                    j.check()
                    if not direct_mp4:
                        j.report = lambda f, msg: report(0.60 + min(0.39,1.30*f), msg)
                        return fitted, narration.save_track(j,video,fitted,clips,opts)
                    report(0.60, "Trộn âm và xuất MP4")
                    j.report = lambda f, msg: report(0.60 + 0.40 * f, msg)
                    return fitted, export(video, fitted, clips, opts, out, name, j, "mp4"), j.track
                return paths
            finally:
                j.report = report
                self.stats["charges"] += (
                    (self.stats["generated"] - old) * cfg["price"] / 1e6
                )

        def done(result):
            if not single:
                self.output.refresh_tracks(result[-1])
                self.status.setText("Đã lưu bản đọc • " + result[-1].name)
            if direct_mp4:
                fitted, path, track = result
                if not existing_transcript:
                    self.show_timing(rows, fitted)
                self.output.last = path.parent
                self.storage.complete(path, auto_voice, delivery=delivery)
            elif single:
                self.play(result[0])
            else:
                self.show_timing(rows, result[0])
                self.tabs.setCurrentIndex(4)

        if not single:
            resume13.start(self, rows,cfg,tasks,"auto_voice" if auto_voice else "mp4" if direct_mp4 else "voice",
                           args={"delivery": delivery} if delivery is not None else None)
        self.run(action, done)

    def report_settings(self, mode, start):
        return dict(mode=mode, start=start, rate="Không quét trong lần này • Đã đặt " + self.ocr.rate_label(),
                    review="Dùng bảng Biên tập, không duyệt lại • " + self.editor.receipt.text()[:250] + " • " + ("Việt → Việt Qwen đã bật" if self.options.state().get("polish") else "Việt → Việt tắt"),
                    source="Không dịch lại • OCR đã đặt " + self.ocr.engine.currentText() + " • Lab đã đặt " + self.lab.language.currentText())

    def timing_options(self, cfg):
        return dict(
            **self.mixer.cfg(),
            low=cfg["low"],
            high=cfg["high"],
            rate=cfg["rate"],
            reach=cfg["reach"],
            overlap=cfg["overlap"],
            extend=self.editor.extend.isChecked(),
            fast_export=self.output.fast.isChecked(), quick_mp4=self.output.mp4_mode.currentIndex()==1,
            quick_original_pct=self.output.quick_original_pct.value(),
            delogo=self.output.delogo.isChecked(),
            quality=[0, 18, 23][self.output.quality.currentIndex()],
        )

    def show_timing(self, rows, fitted):
        if rows != fitted:
            self.editor.fill(fitted)
            self.editor.snapshot = rows
            self.editor.undo_button.setEnabled(True)
        note = summary(fitted, self.video["duration"])
        self.editor.receipt.setText(note)
        self.studio.timing.setText(note)

    def ready(self):
        rows, cfg, tasks, q = self.quote()
        if q["requests"]:
            raise ValueError("Cần tạo giọng cho các dòng mới hoặc đã sửa.")
        return self.video, rows, [p for p, _, _ in tasks], self.timing_options(cfg)

    def retime(self):
        v, rows, paths, opts = self.ready()
        self.run(
            lambda j: align(rows, paths, v["duration"], opts, j),
            lambda result: self.show_timing(rows, result[0]),stage="timing",args=dict(cache=[p.name for p in paths]),
        )

    def preview_mix(self):
        if not self.check_mix(False):return
        track = self.output.tracks.currentData()
        if track:
            v, rows = self.require(), self.editor.rows()
            validate(rows, v["duration"])
            opts = dict(self.mixer.cfg(), track=track)
        else:
            v, rows, paths, opts = self.ready()
        offset = min(self.now(), max(0, v["duration"] - 0.1))
        path = Path(self.tmp.name) / (uuid.uuid4().hex + ".wav")

        def action(j):
            from core.finishing import extended_video

            if track:
                fitted, clips = narration.selected(track, rows, v, j), []
            else:
                fitted, clips = align(rows, paths, v["duration"], opts, j)
            with tempfile.TemporaryDirectory() as tmp:
                mix(
                    extended_video(v, fitted),
                    fitted,
                    clips,
                    opts,
                    Path(tmp),
                    path,
                    j,
                    offset,
                    True,
                )
            return fitted

        def done(fitted):
            if not track:
                self.show_timing(rows, fitted)
            self.play(path)

        self.run(action, done,stage="mix",args=dict(cache=[p.name for p in paths] if not track else []))

    def auto_process(self):
        start = time.monotonic()
        from core import local_review as ai, builtin_qwen as q, ai_inventory as inv
        from core.context_review import parse_names
        from core.video_exporter import check_name
        from core.subtitle_detector import scan
        from core.ocr_engine import FOREIGN
        from core.finishing import filter_dialogue

        if self.worker:
            return
        v = self.require()
        from .auto27 import workflow_steps
        steps = workflow_steps(self)
        if steps["render"] and not self.check_mix():return
        if not self.restarting and [w.value() for w in self.options.rect] != self.options.initial:
            self.options.apply_roi()
        roi = self.importer.selected_roi()
        span = self.ocr.read_span()
        backend = self.ocr.engine.currentText()
        import re
        from .subtitle_ocr_tab import frequency

        foreign = backend in FOREIGN
        rate = frequency(self.ocr.fps.currentText())
        rate_label = self.ocr.rate_label()
        threshold = self.ocr.conf.value()
        previous = self.editor.rows() if self.editor.table.rowCount() else []
        if previous and not self.restarting and not self.ask(
            "Quét lại video và thay bảng hiện tại bằng kết quả Auto Process?"
        ):
            return
        # Read the exact selected engine, including multi-frame OCR.
        # Do not mutate the user's settings when starting a job.
        cfg = self.studio.cfg()
        secret = self.studio.secret()
        opts = self.timing_options(cfg)
        out = Path(self.output.path.text())
        if not out.is_absolute():
            raise ValueError("Chọn thư mục xuất hợp lệ.")
        name = check_name(self.output.name.text().strip(), "mp4")
        names = parse_names(self.editor.names)
        preferred = self.deep_model.currentText().strip().removeprefix("Ollama/")
        from .workspace import read
        saved_args = read(self.restarting, {}).get("args", {}) if self.restarting else {}
        # Old pending jobs were scanned with these flags off. Keep their keys
        # compatible; new runs respect the user's OCR checkboxes.
        scan_flags = saved_args.get("scan_flags", dict(dedupe=False, filter_noise=False)) if self.restarting else dict(
            dedupe=self.ocr.merge.isChecked(), filter_noise=self.ocr.noise.isChecked())
        delivery = saved_args.get("delivery", self.storage.delivery(True))
        self.ocr.show_rate()
        if steps["render"] and not self.options.allow(cfg):
            return
        cloud = cfg["backend"] in ("Azure", "Google")
        if steps["render"] and cloud and not cfg["price"]:
            raise ValueError("Nhập đơn giá trong Giọng AI hoặc chọn Piper miễn phí.")

        from core import offline_nmt as nmt
        info = dict(mode="Auto Process", start=start, rate=rate_label, source=backend)
        voice_dir = self.workspace.voice_dir()
        translator = self.ocr.language_translator.currentText()
        model = translator if foreign else preferred if steps["ai"] else None
        polish_model = preferred if steps.get("polish") else None
        from .auto27 import require_model, describe
        summary = describe(self, delivery, steps)
        from core import cleaning302
        cleaning=cleaning302.policy(self)
        cleaning_home=self.workspace.home
        doubts=set()  # start times of lines kept for a later look; Auto never waits

        def doubt_note():
            return f" • {len(doubts)} dòng nghi ngờ, xem Cleaning/*-review.txt" if doubts else ""

        def review(j):
            j.report(0, summary)
            for selected in dict.fromkeys([model, polish_model]):
                if selected and selected != nmt.NAME:
                    require_model(selected, j, ai, q, inv)
            if model and model not in (nmt.NAME, q.NAME):
                j.ollama_revision = (inv.tags() or {}).get(model)
            report = j.report
            try:
                j.report = lambda f, msg: report(
                    0.5 * f, f"1/7 Quét phụ đề • {rate_label} • " + msg
                )
                frame_decisions = []
                first = cleaning302.frame_filter(
                    cleaning,backend,scan_flags["dedupe"],scan_flags["filter_noise"],
                    j,cleaning_home,frame_decisions
                ) if steps["first"] else None
                rows = scan(
                    v,
                    roi,
                    backend,
                    rate,
                    threshold,
                    j,
                    True,
                    dedupe=scan_flags["dedupe"],
                    filter_noise=scan_flags["filter_noise"],
                    span=span,
                    safe_clean=cleaning is not None, before_frames=first,
                )
                j.check()
                report(
                    0.5,
                    "2/7 Chuẩn bị phụ đề ngoại ngữ"
                    if foreign
                    else ("2/7 Chuẩn bị câu đã đối chiếu" if first else "2/7 Thanh lọc trước AI"),
                )
                decisions=None
                if first is not None:
                    filtered = rows
                    decisions = frame_decisions
                elif cleaning is not None and not foreign:
                    current=cleaning if steps["first"] else dict(cleaning,mode="safe")
                    decisions=cleaning302.analyze(rows,current,merge=scan_flags["dedupe"],noise=scan_flags["filter_noise"],job=j,continuous_ocr=steps["first"])
                    cleaning302.report(cleaning_home,"before-ai",decisions,cleaning)
                    filtered=cleaning302.result(decisions) if steps["first"] else rows
                else:
                    filtered=rows if foreign or not steps["first"] else [b for _,b in filter_dialogue(rows) if b]
                j.check()
                if not filtered:
                    raise ValueError(
                        "Không còn câu sau Thanh lọc lần 1. Hãy quét thủ công để xem lại vùng chữ và các câu ngắn."
                    )
                j.report = lambda f, msg: report(
                    0.52 + 0.43 * f,
                    ("3/7 Dịch sang Việt • " if foreign else "3/7 AI cục bộ • ")
                    + msg,
                )
                if foreign:
                    from core.translate import translate

                    groups = translate(filtered, "Anh" if backend=="Anh • Đa khung" else backend, model, "", j)
                    missing = [
                        str(i)
                        for i, (_, b) in enumerate(groups, 1)
                        if not b or (backend in ("Trung giản thể", "Trung phồn thể", "Nhật", "Hàn") and re.search(r"[぀-ヿ一-鿿가-힣]", b["text"]))
                    ]
                    if missing:
                        raise ValueError(
                            "AI còn để lại chữ nguồn ở dòng "
                            + ", ".join(missing[:10])
                            + ". Dùng Quét phụ đề rồi Dịch sang Việt để duyệt."
                        )
                else:
                    if cleaning is not None and steps["ai"] and decisions is not None:
                        if steps["first"] and cleaning["mode"]!="safe":
                            j.focus_ids=cleaning302.focus(decisions)
                            if cleaning["mode"]=="deep":
                                j.focus_ids.update(i for i,r in enumerate(filtered) if ai.suspicious(r,names))
                        else:
                            j.focus_ids=None
                        groups=cleaning302.guard_ai(filtered,ai.review(filtered,names,model,j),cleaning)
                    else:
                        groups=ai.review(filtered,names,model,j) if steps["ai"] else [([r],r) for r in filtered]
            finally:
                j.report = report
            j.check()
            report(0.96, "4/7 Thanh lọc sau AI")
            from core.vietcheck import marker

            checked = [b for _, b in groups if b and (cleaning is not None or not marker(b["text"]))]
            info["review"] = ("Dịch • " if foreign else "Duyệt • ") + model if steps["ai"] or foreign else "Tắt"
            if steps.get("polish") and checked:
                before_polish=checked
                checked, used = ai.polish(checked, j, polish_model)
                if cleaning is not None:
                    checked=[b for _,b in cleaning302.guard_ai(before_polish,[([a],b) for a,b in zip(before_polish,checked)],cleaning)]
                info["review"] += " + Việt → Việt • " + used
            after=None
            if cleaning is not None:
                final_cfg=cleaning if steps["second"] else dict(cleaning,mode="safe")
                after=cleaning302.analyze(checked,final_cfg,merge=scan_flags["dedupe"],noise=scan_flags["filter_noise"],job=j)
                cleaning302.report(cleaning_home,"after-ai",after,cleaning)
                doubts.update(d["group"][0]["start"] for d in [*(decisions or []),*after]
                              if d["best"] and cleaning302.doubtful(d))
            accepted = [
                dict(b, status="approved")
                for _, b in (
                    [(d["group"],d["best"]) for d in after] if after is not None and steps["second"] else filter_dialogue(checked, keep_short=foreign)
                    if steps["second"]
                    else [([r], r) for r in checked]
                )
                if b
            ]
            if not accepted:
                raise ValueError(
                    "Không còn lời thoại sau khi lọc. Kiểm tra vùng quét hoặc dùng Quét phụ đề để duyệt thủ công."
                )
            partial_starts = {r["start"] for r in rows if r.get("incomplete")}
            for entry in accepted:
                if entry["start"] in partial_starts:
                    entry.update(status="ocr",confidence=min(.45,threshold*.8),review="Needs Review • Có thể thiếu dòng")
            validate(accepted, v["duration"])
            j.check()
            return (
                rows,
                len(filtered),
                accepted,
                (plan(accepted, cfg,voice_dir) if steps["render"] else ([], {})),
            )

        def reviewed(result):
            rows, first_count, accepted, (tasks, cost) = result
            self.editor.fill(accepted)
            self.editor.snapshot = previous or rows
            self.editor.undo_button.setEnabled(True)
            self.editor.receipt.setText(
                f"Quét {len(rows)} ({rate_label}) • Thanh lọc lần 1 còn {first_count} • Sau AI và Thanh lọc lần 2 còn {len(accepted)}" + doubt_note()
            )
            if not steps["render"]:
                self.tabs.setCurrentIndex(2)
                return
            if (
                cloud
                and cost["chars"]
                and not self.ask(
                    f"{cfg['backend']} • {cost['chars']} ký tự mới • Ước tính {cost['usd']:.6f} USD.\nGửi lời thoại đã duyệt để tạo giọng tính phí và xuất MP4?"
                )
            ):
                resume13.start(self,accepted,cfg,tasks,"auto_voice",args={"delivery": delivery})
                self.pending_voice=None
                return

            def render(j):
                narration.setup(j,accepted,cfg,out,name,info)
                report = j.report

                def stage(lo, hi, title):
                    report(lo, title)
                    j.report = lambda f, msg: report(
                        lo + (hi - lo) * f, title + " • " + msg
                    )

                stage(0, 0.4, "5/7 Tạo giọng")
                before = self.stats["generated"]
                try:
                    paths = generate(
                        tasks, secret, j, self.stats, cost["chars"], self.retry_keys
                    )
                finally:
                    self.stats["charges"] += (
                        (self.stats["generated"] - before) * cfg["price"] / 1e6
                    )
                stage(0.4, 0.5, "6/7 Căn thời gian")
                fitted, clips = align(accepted, paths, v["duration"], opts, j)
                stage(0.5, 1, "7/7 Trộn âm và xuất MP4")
                return fitted, export(v, fitted, clips, opts, out, name, j), j.track

            def finished(result):
                fitted, path, track = result
                self.output.refresh_tracks(track)
                self.show_timing(accepted, fitted)
                self.editor.receipt.setText(
                    f"Quét {len(rows)} ({rate_label}) • Thanh lọc lần 1 còn {first_count} • Sau AI và Thanh lọc lần 2 còn {len(accepted)}" + doubt_note()
                )
                self.editor.snapshot = previous or rows
                self.editor.undo_button.setEnabled(True)
                self.output.last = path.parent
                self.status.setText(f"Hoàn tất • {path.name} • {track.name}")
                self.storage.complete(path, True, delivery=delivery)

            resume13.start(self,accepted,cfg,tasks,"auto_voice",args={"delivery": delivery})
            self.run(render, finished)

        self.run(review, reviewed, stage="auto", args={"scan_flags":scan_flags, "delivery":delivery, **({"cleaning302":cleaning} if cleaning is not None else {})})

    def export(self, kind):
        direct = kind=="mp4" and getattr(self,"route301","")=="mux301" and self.cfg.get("standalone301",False)
        if not direct and not self.check_mix(kind=="mp4"):return
        track = self.output.tracks.currentData() if kind == "mp4" else None
        standalone=direct
        if track:
            v, rows = self.require(), self.editor.rows()
            if not direct and self.output.mp4_mode.currentIndex()==1:
                try:
                    if not rows:raise ValueError("Bảng thoại trống.")
                    narration.verify(track,rows)
                except ValueError as mismatch:
                    standalone=self.ask(
                        f"{mismatch}\n\n{Path(track).name}\n"
                        f"Âm gốc {self.output.quick_original_pct.value()}% • MP3 100%\n"
                        "Ghép trực tiếp MP3 đã căn sẵn? Chỉ kiểm tra thời lượng, không xác minh từng câu. "
                        "Giữ bảng hiện tại và không xuất transcript kèm phim.\n\n"
                        "Chọn Có để ghép hoặc Không để quay lại.")
                    if not standalone:return
            if not standalone:validate(rows, v["duration"])
            opts = dict(self.mixer.cfg(), track=track, fast_export=self.output.fast.isChecked(), quick_mp4=direct or self.output.mp4_mode.currentIndex()==1,
                        quick_original_pct=self.output.quick_original_pct.value(),
                        delogo=self.output.delogo.isChecked(), quality=[0,18,23][self.output.quality.currentIndex()])
        else:
            v, rows, paths, opts = self.ready()
        out = Path(self.output.path.text())
        if not out.is_absolute():
            raise ValueError("Chọn thư mục xuất hợp lệ.")
        name = check_name(self.output.name.text().strip(), "mp4")
        meta = self.project()
        meta.update(settings=self.workspace.snapshot(), source=self.lab.raw())

        def action(j):
            j.audio_language="en" if meta.get("tts",{}).get("native_en") else "vi"
            if standalone:
                fitted, clips = narration.standalone(track,v,j), []
            elif track:
                fitted, clips = narration.selected(track, rows, v, j), []
            else:
                fitted, clips = align(rows, paths, v["duration"], opts, j)
            return fitted, export(v, fitted, clips, opts, out, name, j, kind, meta)

        def done(result):
            fitted, path = result
            if not track:
                self.show_timing(rows, fitted)
            else:
                self.status.setText("Đã xuất với bản đọc • " + Path(track).name)
            self.output.last = path.parent if kind == "mp4" else path
            if kind == "mp4":
                return self.storage.complete(path,delivery={"clean":False} if standalone else None)
            store.remember(*path.iterdir())
            if self.ask("Đã xuất thành công. Mở thư mục?\n" + str(path)):
                folder(self.output.last)

        self.run(action, done,stage="export",args=dict(kind=kind,cache=[p.name for p in paths] if not track else []))

    def reset_process(self, purge=None):
        if self.worker:
            return
        if purge is None and not self.ask(
            "Dọn phiên hiện tại? Lời thoại chưa lưu, tiến độ OCR, tệp xem thử và bộ đệm giọng/AI tạo trong phiên sẽ bị xóa. Tạo lại giọng trả phí có thể phát sinh phí.\n\nGiữ video gốc, tệp đã xuất, dự án đã lưu, mô hình AI và bộ lọc."
        ):
            return
        if purge is None and not self.workspace.flush(True):
            return
        if purge is not None:
            self.workspace.busy=True
            self.workspace.watch.stop()
            self.workspace.delay.stop()
            self.workspace.last=""
            self.workspace.known.clear()
            self.merger.fill([])
            self.output.tracks.clear()
            self.output.tracks.addItem("Dùng bộ nhớ đệm theo cài đặt giọng",None)
            self.cutter.a.clear()
            self.cutter.b.clear()
            self.cutter.note.setText("Mở một video để cắt.")
        if self.project_lock:self.project_lock.unlock()
        self.project_lock=None
        project16.display(self,None)
        self.workspace.home = self.workspace.root / "Draft"
        self.deep_last = None
        self.lab.source_name = ""
        self.lab.source_ext = ".txt"
        self.lab.source.clear()
        self.lab.refresh()
        self.listen.stop()
        self.listen.setSource(QUrl())
        p = self.player
        p.generation += 1
        p.shutdown()
        p.last_proxy = None
        p.seek.setRange(0, 0)
        p.view.image = QImage()
        p.view.message = "Kéo video vào đây"
        p.view.area = QRect()
        p.view.masks = []
        p.view.marking = False
        p.view.pending = p.view.anchor = None
        p.view.update()
        p.info.setText("Chưa chọn video")
        p.time.setText(stamp(0))
        self.video = None
        self.importer.mask_status()
        self.importer.set_roi((0, 0.75, 1, 1), False)
        self.ocr.reset_video({})
        self.ocr.result.setText("")
        self.ocr.crop.setText("Hình vùng chữ sẽ hiện ở đây khi quét")
        self.editor.find.clear()
        self.editor.names = ""
        self.editor.multi.setChecked(False)
        self.editor.fill([])
        self.studio.cost.clear()
        self.studio.timing.clear()
        self.output.name.setText("video")
        self.output.last = None
        self.retry_keys.clear()
        for key in self.stats:
            self.stats[key] = 0
        self.tabs.setCurrentIndex(0)
        old = self.tmp
        self.tmp = tempfile.TemporaryDirectory()
        items = self.generated_files

        def clean(j):
            failed = 0
            count = 0
            try:
                old.cleanup()
            except OSError:
                failed += 1
            if purge is not None:
                deleted,errors=store.remove(purge)
                return len(deleted),failed+len(errors)
            deleted, errors = store.remove(store.inventory(session=items))
            for path in deleted:
                items.pop(path,None)
            return len(deleted),failed+len(errors)

        def done(result):
            count, failed = result
            if purge is not None:
                self.generated_files={}
                self.workspace.busy=False
                self.workspace.dirty=False
                self.workspace.prev=None
                self.workspace.watch.start()
                self.status.setText(f"Vệ sinh bộ nhớ • Đã xóa {count} tệp • Bỏ qua hoặc lỗi {failed}")
                return
            self.bar.setValue(0)
            self.clock.clear()
            self.studio.stats.clear()
            self.status.setText(f"Đã dọn phiên • Xóa {count} tệp đệm • Chọn video mới")
            if failed:
                self.info(
                    f"Còn {failed} mục chưa dọn được. Đóng tệp đang sử dụng và thử lại."
                )

        self.run(clean, done,no_retry=True)
        self.stop.setEnabled(False)


# The installed launcher imports Window by name. Keep that ABI for cumulative updates.
import sys as _sys
EditorWindow=Window
if (getattr(_sys,"frozen",False) or Path(_sys.argv[0]).name=="main.py") and not any(x in _sys.argv for x in ("--setup-ai","--setup-qwen","--classic")):
    if "--fifo3" in _sys.argv:
        from .runner30 import Runner as Window
    else:
        from .dashboard30 import Dashboard as Window
