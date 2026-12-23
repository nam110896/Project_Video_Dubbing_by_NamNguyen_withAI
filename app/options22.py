from .widgets import *
from tts.multi import VIE, EDGE, SAMPLE, voices
from tts.tts_cache import plan
from tts.voice_manager import generate
from core.reading_range import parse_skip
from PySide6.QtWidgets import QSpinBox


class Settings(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "Cài đặt")
        row(
            self.box,
            btn("Lưu cài đặt", self.make_default, True),
            btn("Khôi phục cài đặt đã lưu", self.restore_saved),
            btn("Khôi phục mặc định gốc", lambda: m.workspace.reset()),
        )
        self.box.addWidget(
            label(
                "Lưu áp dụng cho phim hiện tại, lần mở sau và phim mới. Phim cũ giữ cấu hình riêng."
            )
        )
        self.summary35=label("")
        self.box.addWidget(self.summary35)
        self.links = []
        self.checks = {}
        title(self.box, "Giọng đọc và âm lượng")
        self.worker_control=QSpinBox()
        self.worker_control.setRange(1,10)
        self.worker_control.valueChanged.connect(m.studio.workers.setValue)
        self.worker_info=label("")
        self.worker_list=label("")
        self.form(
            ("Language",self.bind(m.studio.language)),
            ("Bộ đọc", self.bind(m.studio.backend)),
            *[("Vai " + k, self.bind(w)) for k, w in m.studio.voices.items()],
            ("Số câu song song", self.worker_control),
            ("VieNeu • chế độ", self.bind(m.studio.nano_mode)),
        )
        self.box.addWidget(self.worker_info)
        self.box.addWidget(self.worker_list)
        self.box.addWidget(btn("Xem các chế độ trong Property",lambda: m.tabs.setCurrentIndex(m.property_index)))
        row(
            self.box,
            label("Tốc độ"),
            self.bind(m.studio.rate),
            label("Nghỉ cuối câu (s)"),
            self.bind(m.pause),
        )
        title(self.box,"Xuất MP4 • Auto Process và xuất thủ công")
        self.mp4_mode=self.bind(m.output.mp4_mode)
        self.form(("Chế độ xuất MP4",self.mp4_mode))
        from .export_tab import quick_volume_control
        self.quick_volume_panel, self.quick_original_pct, self.quick_volume_slider = quick_volume_control(
            self.bind(m.output.quick_original_pct))
        self.box.addWidget(self.quick_volume_panel)
        self.mix_hint=label("")
        self.box.addWidget(self.mix_hint)
        self.normal_mix=QWidget()
        form=QFormLayout(self.normal_mix)
        form.setContentsMargins(0,0,0,0)
        self.mix_mode=self.bind(m.mixer.mode)
        form.addRow("Trộn âm",self.mix_mode)
        self.mix_levels={}
        for k, name in zip(
            ("voice", "original", "dialog", "music"),
            ("Giọng Việt", "Tổng gốc", "Hội thoại", "Nhạc và hiệu ứng"),
        ):
            self.mix_levels[k]=self.bind(m.mixer.percent[k])
            form.addRow(name + " (%)", self.mix_levels[k])
        form.addRow(btn("Mở tab Trộn âm để chỉnh chi tiết",lambda:m.tabs.setCurrentIndex(4)))
        self.box.addWidget(self.normal_mix)
        title(self.box, "Vùng lấy phụ đề và OCR")
        self.ocr_engine = self.bind(m.ocr.engine)
        self.form(
            ("Ngôn ngữ / OCR", self.ocr_engine),
            ("Dịch ngoại ngữ", self.bind(m.ocr.language_translator)),
            ("Gộp câu tương tự", self.bind(m.ocr.merge)),
            ("Lọc chữ rác OCR", self.bind(m.ocr.noise)),
            ("Tần suất", self.bind(m.ocr.fps)),
            ("Tin cậy", self.bind(m.ocr.conf)),
            ("Bỏ đầu", self.bind(m.ocr.intro)),
            ("Bỏ cuối", self.bind(m.ocr.outro)),
            ("AI chuyên sâu", self.bind(m.deep_model)),
        )
        self.rect = [number(0, 100, 0, 0.5, 2) for _ in range(4)]
        row(
            self.box,
            *[
                x
                for n, w in zip(("Trái", "Trên", "Phải", "Dưới"), self.rect)
                for x in (label(n + " %"), w)
            ],
        )
        row(
            self.box,
            btn("Áp dụng vùng", self.apply_roi),
            btn("Vẽ vùng / vùng né", lambda: m.tabs.setCurrentIndex(0)),
        )
        title(self.box, "Thanh lọc V2")
        from .cleaning302_ui import mode_box, open_dictionary
        self.cleaning302=mode_box()
        row(self.box,self.cleaning302,btn("Cập nhật dữ liệu Thanh lọc",lambda:open_dictionary(self)))
        self.box.addWidget(label("Cân bằng: Python sửa quy tắc đã kiểm định. Chuyên sâu: kiểm tra thêm câu nghi vấn bằng AI trong lượt có AI."))
        title(self.box, "Các bước xử lý")
        for k, title_ in [
            ("first", "Thanh lọc trước AI"),
            ("ai", "AI sửa OCR cục bộ"),
            ("polish", "Qwen • Việt → Việt sau duyệt AI hoặc dịch tự động (thêm một lượt)"),
            ("second", "Thanh lọc sau AI"),
            ("send", "Chuyên sâu • Gửi sang Biên tập"),
            ("render", "Auto Process • Tạo giọng và xuất MP4"),
            ("mix", "Biên tập • Trộn với âm gốc"),
            ("mp4", "Biên tập • Xuất MP4 sau khi tạo giọng"),
        ]:
            w = self.checks[k] = QCheckBox(title_)
            w.setChecked(k != "polish")
            self.box.addWidget(w)
        self.box.addWidget(
            label(
                "Ba mục đầu áp dụng cho quét chuyên sâu và Auto Process. Khi Process Language đọc ngoại ngữ, bước dịch vẫn chạy. Luôn kiểm tra mốc thời gian."
            )
        )
        title(self.box, "Xuất video")
        self.folder_edit=self.bind(m.output.path)
        self.form(
            ("Thư mục", self.folder_edit),
            ("Khung hình", self.bind(m.encode.resolution)),
            ("FPS", self.bind(m.encode.fps)),
            ("Encoder", self.bind(m.encode.codec)),
            ("Video kb/s", self.bind(m.encode.video)),
            ("Âm thanh kb/s", self.bind(m.encode.audio)),
        )
        row(
            self.box,
            btn("Chọn thư mục", m.output.select),
            btn("Lưu cài đặt", self.make_default, True),
            btn("Khôi phục cài đặt đã lưu", self.restore_saved),
        )
        m.output.mp4_mode.currentIndexChanged.connect(self.update_export)
        m.output.quick_original_pct.valueChanged.connect(self.update_export)
        self.checks["render"].toggled.connect(self.update_export)
        self.reload()
        self.box.addStretch()

    def update_export(self,*_):
        quick=self.m.output.mp4_mode.currentIndex()==1
        self.quick_volume_panel.setEnabled(quick)
        self.quick_volume_panel.setVisible(quick)
        self.normal_mix.setEnabled(not quick)
        self.normal_mix.setVisible(not quick)
        self.checks["mix"].setEnabled(not quick)
        mode="Nhanh" if quick else "Bình thường"
        self.checks["render"].setText("Auto Process • Tạo giọng và xuất MP4 "+mode)
        hint=(f"Nhanh • Âm gốc {self.m.output.quick_original_pct.value()}% + giọng lồng 100%. Áp dụng cho cả xuất thủ công và Auto Process."
              if quick else "Bình thường • Chỉnh cách trộn và âm lượng bên dưới. Auto Process dùng các mức đã chọn.")
        if not self.checks["render"].isChecked():
            hint+="\nAuto Process đang dừng ở Biên tập. Bật Tạo giọng và xuất MP4 để xuất tự động."
        self.mix_hint.setText(hint)
        self.m.ocr.show_rate()


    def bind(self, w):
        if isinstance(w, QComboBox):
            c = combo([])

            def sync(*a):
                c.blockSignals(True)
                c.clear()
                c.setEditable(w.isEditable())
                c.addItems([w.itemText(i) for i in range(w.count())])
                c.setCurrentText(w.currentText())
                c.blockSignals(False)

            c.currentTextChanged.connect(w.setCurrentText)
            w.currentTextChanged.connect(sync)
        elif isinstance(w, QCheckBox):
            c = QCheckBox()
            c.toggled.connect(w.setChecked)
            w.toggled.connect(c.setChecked)
            sync = lambda: c.setChecked(w.isChecked())
        elif isinstance(w, QLineEdit):
            c = QLineEdit()
            c.textChanged.connect(w.setText)
            w.textChanged.connect(c.setText)
            sync = lambda: c.setText(w.text())
        else:
            c = QSpinBox() if isinstance(w, QSpinBox) else QDoubleSpinBox()
            c.setRange(w.minimum(), w.maximum())
            c.setSingleStep(w.singleStep())
            c.valueChanged.connect(w.setValue)
            w.valueChanged.connect(c.setValue)
            sync = lambda: c.setValue(w.value())
        self.links.append(sync)
        sync()
        return c

    def state(self):
        return {k: w.isChecked() for k, w in self.checks.items()}

    def restore(self, state):
        for k, w in self.checks.items():
            w.setChecked(state.get(k, k != "polish"))
        self.reload()

    def showEvent(self, event):
        super().showEvent(event)
        self.reload()

    def refresh_workers(self):
        from core.performance18 import LOCAL, ENGINES, current, engine_workers
        s=self.m.studio
        policy=current()
        self.worker_control.blockSignals(True)
        self.worker_control.setValue(s.workers.value())
        self.worker_control.blockSignals(False)
        self.worker_control.setEnabled(s.backend.currentText() not in LOCAL)
        self.worker_control.setToolTip(s.workers.toolTip())
        self.worker_info.setText(s.worker_note.text())
        self.worker_list.setText("Dự kiến theo bộ đọc (các vai dùng chung) • "+"   |   ".join(
            f"{k} {engine_workers(k,policy,s.worker_counts.get(k,1))}" for k in ENGINES))

    def reload(self):
        self.update_export()
        self.m.studio.refresh_workers()
        self.refresh_workers()
        for sync in self.links:
            sync()
        for w, x in zip(self.rect, self.m.player.view.roi):
            w.setValue(x * 100)
        self.initial = [w.value() for w in self.rect]

    def apply_roi(self):
        l, t, r, b = [w.value() / 100 for w in self.rect]
        if not (l < r and t < b) or (l, t, r, b) == (0, 0, 1, 1):
            raise ValueError("Chọn vùng chữ nhỏ hơn toàn ảnh và kiểm tra bốn cạnh.")
        self.m.importer.set_roi((l, t, r, b), True)
        self.initial = [w.value() for w in self.rect]

    def save(self):
        m = self.m
        if [w.value() for w in self.rect] != self.initial:
            self.apply_roi()
        for w in (m.ocr.intro, m.ocr.outro):
            parse_skip(w.text())
        if m.video:
            m.ocr.read_span()
        if not m.workspace.flush(True):
            raise ValueError("Chưa lưu được thiết lập.")
        m.status.setText("Đã lưu cài đặt")

    def make_default(self):
        from .workspace import put
        from .auto27 import describe
        self.save()
        ws = self.m.workspace
        cfg = ws.snapshot()
        if ws.portable:
            cfg["folder"] = ws.base()["folder"]
        put(ws.profile_path("default"),cfg)
        ws.active = "default"
        ws.global_cfg = cfg
        ws.profile.setCurrentText("default")
        if not ws.flush(True):
            raise ValueError("Không lưu được phiên làm việc.")
        masks = [" / ".join(f"{v*100:.2f}%" for v in r) for r in cfg["base"]["masks"]]
        self.summary35.setText("Đã lưu cho lần mở sau và phim mới.\n"+describe(self.m)+"\nVùng né watermark • "+(" • ".join(masks) or "Không có"))

    def restore_saved(self):
        from .workspace import read
        ws = self.m.workspace
        saved = read(ws.profile_path("default"))
        if not saved:
            raise ValueError("Chưa có cài đặt mặc định đã lưu.")
        ws.apply(saved)
        self.reload()
        ws.mark()
        self.summary35.clear()
        self.m.status.setText("Đã khôi phục cài đặt đã lưu")

    def allow(self, cfg):
        return True


EN_SAMPLE = "Hello, welcome to the app!"


class Audition(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "Thử giọng • VI / EN")
        self.english_preview = False
        self.sample = QLineEdit(SAMPLE)
        self.box.addWidget(self.sample)
        self.kind = combo([VIE, "Piper", EDGE])
        self.voice = combo([])
        self.role = combo(["A", "B", "C"])
        self.form(("Bộ đọc", self.kind), ("Giọng", self.voice))
        self.kind.currentTextChanged.connect(self.refresh)
        self.note = label("")
        self.box.addWidget(self.note)
        row(
            self.box,
            btn("Nghe thử", self.listen, True),
            btn("Dừng phát", m.listen.stop),
            btn("Câu mẫu Việt", lambda: self.choose_sample(False)),
            btn("English sample", lambda: self.choose_sample(True)),
            btn("Đọc SRT/TXT → WAV", self.read_file),
        )
        row(
            self.box,
            label("Vai"),
            self.role,
            btn("Dùng cho vai này", self.use),
            btn("Mặc định toàn app", self.default),
        )
        self.box.addWidget(
            label(
                "Khi đổi bộ đọc, cả ba vai dùng chung bộ đọc mới. Nút mặc định đặt cùng giọng cho ba vai. Có thể chỉnh riêng trong Cài đặt."
            )
        )
        self.refresh()
        self.box.addStretch()

    def choose_sample(self, english):
        self.sample.setText(EN_SAMPLE if english else SAMPLE)
        if self.english_preview != english:
            self.sync_preview(english)

    def sync_preview(self, english):
        self.english_preview = english
        studio = self.m.studio
        same = bool(studio.language.currentIndex()) == english
        kind = studio.backend.currentText() if same else "Piper" if english else VIE
        if kind not in (VIE, "Piper", EDGE) or (english and kind == VIE):
            kind = "Piper" if english else VIE
        self.kind.model().item(0).setEnabled(not english)
        self.kind.setCurrentText(kind)
        self.refresh()
        if same:
            self.voice.setCurrentText(studio.voices["A"].currentText())

    def preview_ready(self):
        if self.english_preview and self.kind.currentText()=="Piper":
            from core.reader28 import require_english
            try:
                require_english()
            except ValueError:
                return self.m.book.install_en(False)
        return True

    def refresh(self, *a):
        kind = self.kind.currentText()
        names = voices(kind)
        if self.english_preview:
            from core.reader28 import ENGLISH
            names={EDGE:list(ENGLISH[1:3]),"Piper":[ENGLISH[0]]}.get(kind,[])
        self.voice.clear()
        self.voice.addItems(names)
        self.note.setText(
            "Ngoại tuyến • " + str(len(names)) + " giọng"
            if kind in (VIE, "Piper")
            else "Trực tuyến • không cần API key"
            if kind == EDGE
            else "Chọn bộ đọc và cấu hình trong Giọng AI trước khi thử."
        )

    def showEvent(self, event):
        super().showEvent(event)
        if self.sample.text() in (SAMPLE, EN_SAMPLE):
            english = bool(self.m.studio.language.currentIndex())
            self.sample.setText(EN_SAMPLE if english else SAMPLE)
            self.sync_preview(english)

    def use(self, all_roles=False):
        s = self.m.studio
        name = self.voice.currentText()
        if not name:
            raise ValueError("Chưa chọn giọng.")
        s.language.setCurrentIndex(int(self.english_preview))
        s.backend.setCurrentText(self.kind.currentText())
        for k in "ABC" if all_roles else self.role.currentText():
            s.voices[k].setCurrentText(name)
        self.m.options.reload()
        self.m.options.save()

    def default(self):
        self.use(True)
        self.m.options.make_default()

    def listen(self):
        m = self.m
        if not self.preview_ready():
            return
        cfg = dict(m.studio.cfg(), native_en=self.english_preview)
        kind = self.kind.currentText()
        text = self.sample.text().strip()
        if not text or len(text) > 500:
            raise ValueError("Nhập 1–500 ký tự.")
        if kind not in (VIE, "Piper", EDGE) and kind != cfg["backend"]:
            raise ValueError("Chọn bộ đọc trong Giọng AI trước.")
        cfg.update(backend=kind, voices={"A": self.voice.currentText()})
        if kind in (VIE, "Piper", EDGE):
            cfg.update(pitch=0, price=0)
        if not m.options.allow(cfg):
            return
        if kind in ("Azure", "Google") and not m.ask(
            "Gửi câu thử đến dịch vụ trực tuyến có thể tính phí?"
        ):
            return
        tasks, q = plan([dict(text=text, speaker="A")], cfg)
        secret = m.studio.secret()
        m.run(lambda j: generate(tasks, secret, j, m.stats, q["chars"])[0], m.play)

    def read_file(self):
        from core.subtitle_manager import read_txt
        from pathlib import Path
        import soundfile as sf
        import numpy as np
        import uuid
        m = self.m
        path = QFileDialog.getOpenFileName(self, "Chọn phụ đề để đọc", "", "Phụ đề (*.srt *.txt)")[0]
        if not path:
            return
        rows = read_txt(path)
        if not rows or any(not r["text"] or r["end"] <= r["start"] for r in rows):
            raise ValueError("Kiểm tra lời thoại và timestamp.")
        if not self.preview_ready():
            return
        cfg = dict(m.studio.cfg(), native_en=self.english_preview)
        cfg.update(backend=self.kind.currentText(), voices={k:self.voice.currentText() for k in "ABC"}, pitch=0, price=0)
        tasks, q = plan(rows, cfg)
        from core.export_names import available_file
        out = QFileDialog.getSaveFileName(self, "Lưu WAV đọc tuần tự (không căn thời gian video)", str(available_file(Path(path).with_name(Path(path).stem + "_voice.wav"))), "WAV (*.wav)")[0]
        if not out:
            return
        out = Path(out)
        if out.suffix.lower() != ".wav":
            out = out.with_suffix(".wav")
        if out.exists():
            raise ValueError("Chọn tên WAV mới để tránh ghi đè.")
        def work(j):
            paths = generate(tasks, {}, j, m.stats, q["chars"], m.retry_keys)
            temporary = out.with_name(uuid.uuid4().hex + ".wav")
            # Stream one cue at a time, standard 24 kHz, mono, with 250 ms pause.
            try:
                with sf.SoundFile(str(temporary), "w", samplerate=24000, channels=1, subtype="PCM_16") as f:
                    for i, p in enumerate(paths):
                        j.check()
                        audio, sr = sf.read(str(p), dtype="float32", always_2d=True)
                        audio = audio.mean(axis=1)
                        if sr != 24000:
                            converted = temporary.with_suffix(".resample.wav")
                            try:
                                j.run(["-i",p,"-ar",24000,"-ac",1,converted])
                                audio, _ = sf.read(str(converted), dtype="float32")
                            finally:
                                converted.unlink(missing_ok=True)
                        f.write(audio)
                        if i+1 < len(paths):
                            f.write(np.zeros(6000,dtype="float32"))
                j.check()
                store.fresh(out)
                temporary.replace(out)
                store.remember(out)
                return out
            finally:
                temporary.unlink(missing_ok=True)
        m.run(work, m.play)
