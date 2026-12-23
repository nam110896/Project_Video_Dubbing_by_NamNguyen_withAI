from .widgets import *
from config.settings import VOICE, verify
from tts.azure_tts import AZURE
from tts.google_tts import Google


class Studio(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "04   AI Voice")
        self.language=combo(["Vietnamese","English"])
        self.voice_memory={}
        self.lang_status=label("")
        row(self.box,label("Language"),self.language,self.lang_status)
        self.backend = combo(
            ["VieNeu-TTS", "Piper", "Edge TTS", "Azure", "Google", "Local API"]
        )
        self.local_model = QLineEdit()
        self.local_model.setPlaceholderText(
            "Model giọng Việt XTTS/F5 qua 127.0.0.1:8000/v1/audio/speech"
        )
        self.box.addWidget(self.local_model)
        self.preset = combo(
            ["Trung tính", "Thuyết minh nam", "Thuyết minh nữ", "Tùy chỉnh"]
        )
        row(
            self.box,
            self.backend,
            self.preset,
            btn("Kiểm tra mô hình", lambda: m.run(lambda j: verify(), m.info)),
        )
        self.key = QLineEdit()
        self.key.setPlaceholderText("Khóa Azure • chỉ trong phiên")
        self.key.setEchoMode(QLineEdit.Password)
        self.region = QLineEdit("eastus")
        self.google = btn("Chọn JSON Google và tải giọng", self.google_list)
        self.file = ""
        row(self.box, self.key, self.region, self.google)
        self.voices = {k: combo([]) for k in "ABC"}
        self.form(*[("Vai " + k, w) for k, w in self.voices.items()])
        self.nano_mode = combo(["Chuẩn • 16 bước", "Nhanh • 8 bước"])
        from PySide6.QtWidgets import QSpinBox
        from core.performance18 import current
        if current()["mode"]=="Low Memory":
            self.nano_mode.setCurrentIndex(1)
        self.worker_defaults = {"VieNeu-TTS":5, "Edge TTS":3, "Piper":1, "Local API":1, "Azure":1, "Google":1}
        self.worker_counts = self.worker_defaults.copy()
        self.workers = QSpinBox()
        self.workers.setRange(1, 10)
        self.workers.setToolTip("Số câu xử lý đồng thời cho bộ đọc đang chọn. Có thể giảm theo tài nguyên hoặc khi gặp lỗi.")
        self.workers.valueChanged.connect(lambda n: self.worker_counts.update({self.backend.currentText():n}))
        self.form(("Số câu song song", self.workers), ("VieNeu • tốc độ xử lý", self.nano_mode))
        self.worker_note=label("")
        self.box.addWidget(self.worker_note)
        self.workers.valueChanged.connect(self.refresh_workers)
        self.rate = number(0.5, 1.35, 1)
        self.pitch = number(-10, 10, 0, 1)
        self.low = number(0.5, 1, 0.85)
        self.high = number(1, 1.35, 1.35)
        row(
            self.box,
            label("Tốc độ"),
            self.rate,
            label("Cao độ (st)"),
            self.pitch,
            label("Giới hạn"),
            self.low,
            self.high,
        )
        self.reach = number(0, 5, 1, 0.25)
        self.overlap = QCheckBox("Cho đọc chồng nếu phải lệch hơn 6 giây")
        self.overlap.setChecked(True)
        row(self.box, label("Mượn mỗi bên (giây)"), self.reach, self.overlap)
        self.timing = label(
            "Ưu tiên khoảng trống → tối đa 1,35× → cho phép chồng lời. Tự giữ hình cuối nếu cần để đọc trọn câu."
        )
        self.box.addWidget(self.timing)
        self.dictionary = QPlainTextEdit()
        self.dictionary.setPlaceholderText(
            "Từ điển phát âm • mỗi dòng một cặp, ví dụ AI=ây ai"
        )
        self.dictionary.setMaximumHeight(64)
        self.box.addWidget(btn("Cập nhật ký tự đọc tiếng",lambda:self.m.book.dictionary_dialog(False)))
        self.price = number(0, 100000, 0, 0.5, 4)
        self.form(("USD / 1 triệu ký tự", self.price))
        self.cost = label("")
        self.box.addWidget(self.cost)
        self.stats = label("")
        self.box.addWidget(self.stats)
        row(
            self.box,
            btn("Ước tính", m.estimate),
            btn("Nghe dòng chọn", lambda: m.generate(True)),
            btn("Căn lại thời gian", m.retime),
            btn("Tạo toàn bộ", lambda: m.generate(False), True),
            btn("Tiếp tục tạo giọng", m.resume_voice),
        )
        self.box.addWidget(
            btn(
                "Tạo lại và nghe dòng chọn • ngoại tuyến",
                lambda: m.generate(True, True),
            )
        )
        self.language.currentIndexChanged.connect(self.switch310)
        self.backend.currentIndexChanged.connect(self.change)
        self.preset.currentIndexChanged.connect(self.apply)
        self.change()

    def refresh_workers(self, *args):
        from core.performance18 import current, engine_workers, LOCAL
        p=current()
        kind=self.backend.currentText()
        for name in LOCAL:
            self.worker_counts[name]=engine_workers(name,p)
        expected=engine_workers(kind,p,self.worker_counts.get(kind,1))
        if kind in LOCAL:
            if self.workers.value()!=expected:
                self.workers.blockSignals(True)
                self.workers.setValue(expected)
                self.workers.blockSignals(False)
            note=f"{kind} • {p['mode']} • dự kiến {expected} câu cùng lúc. Chỉnh tại Property."
        else:
            note=f"{kind} • trần đã đặt {self.workers.value()} • máy dự kiến chạy {expected} câu cùng lúc."
        self.worker_note.setText(note)
        if hasattr(self.m,"options") and hasattr(self.m.options,"refresh_workers"):
            self.m.options.refresh_workers()

    def showEvent(self,event):
        super().showEvent(event)
        self.refresh_workers()

    def switch310(self,index):
        self.voice_memory[1-index]=(self.backend.currentText(),[w.currentText() for w in self.voices.values()])
        kind,names=self.voice_memory.get(index,("Piper" if index else "VieNeu-TTS",[]))
        self.backend.model().item(0).setEnabled(not index)
        if self.backend.currentText()==kind:self.change()
        else:self.backend.setCurrentText(kind)
        for w,name in zip(self.voices.values(),names):
            if name and w.findText(name)>=0:w.setCurrentText(name)

    def ready310(self,interactive=False):
        if self.backend.currentText()=="Local API" and not self.local_model.text().strip():raise ValueError("Local API • Model")
        if self.language.currentIndex()==1 and self.backend.currentText()=="Piper":
            from core.reader28 import require_english
            try:require_english()
            except ValueError:
                if not interactive or not self.m.book.install_en(False):raise
                require_english()
        if not self.voices["A"].currentText().strip():raise ValueError("Chưa chọn giọng.")

    def change(self, *a):
        kind = self.backend.currentText()
        if self.language.currentIndex() and kind=="VieNeu-TTS":
            self.backend.setCurrentText("Piper")
            return
        for w in (self.key, self.region):
            w.setVisible(kind == "Azure")
        self.local_model.setVisible(kind == "Local API")
        self.workers.setValue(self.worker_counts.get(kind, 1))
        self.nano_mode.setEnabled(kind == "VieNeu-TTS")
        if kind in ("VieNeu-TTS","Piper"):
            from core.performance18 import current
            self.workers.setEnabled(False)
            self.workers.setValue(current()["workers"])
            self.workers.setToolTip("Ước tính lúc chọn. Cài giới hạn local tại Property. Số thực tế có thể giảm khi RAM thấp.")
        else:
            self.workers.setEnabled(True)
            self.workers.setToolTip("Số câu xử lý đồng thời")
        self.refresh_workers()
        for voice in self.voices.values():
            voice.setEditable(kind == "Local API")
        self.google.setVisible(kind == "Google")
        for w in (self.pitch, self.price, self.preset):
            w.setEnabled(kind in ("Azure", "Google"))
        self.price.setValue(0)
        self.preset.setCurrentIndex(0)
        self.rate.setValue(1)
        self.pitch.setValue(0)
        from tts.multi import voices

        en=self.language.currentIndex()==1
        from core.reader28 import ENGLISH
        choices=AZURE if kind=="Azure" else voices(kind)
        if en:
            choices={"Piper":[ENGLISH[0]],"Edge TTS":list(ENGLISH[1:3]),"Azure":["en-US-JennyNeural","en-US-GuyNeural","en-US-AriaNeural"]}.get(kind,[])
        self.load_names(choices)
        status={"Azure":"API","Google":"API","Edge TTS":"Online","Local API":"Local API"}.get(kind,"Offline")
        if en and kind=="Piper":
            try:self.ready310()
            except ValueError:status="Install Piper English"
        self.lang_status.setText(status)
        if en:
            self.cost.setText(kind+" • English • "+status)
            return
        if kind in ("VieNeu-TTS", "Edge TTS"):
            self.cost.setText(
                "VieNeu Nano • CPU ngoại tuyến"
                if kind == "VieNeu-TTS"
                else "Edge TTS • Nam Minh / Hoài My • miễn phí."
            )
            return
        self.cost.setText(
            "Piper • 1 giọng Việt, ngoại tuyến, miễn phí."
            if kind == "Piper"
            else "Nhập tên model và giọng do máy chủ cục bộ hỗ trợ."
            if kind == "Local API"
            else "Nhập đơn giá hiện tại. Chỉ gửi câu chưa lưu sau khi bạn xác nhận."
        )

    def load_names(self, names):
        for k, w in self.voices.items():
            w.clear()
            w.addItems(names)
            if k == "B" and len(names) > 1:
                w.setCurrentIndex(1)

    def apply(self, *args):
        i = self.preset.currentIndex()
        if i == 3:
            return
        self.rate.setValue(0.96 if i else 1)
        self.pitch.setValue(0)
        if self.backend.currentText() == "Azure":
            self.voices["A"].setCurrentIndex(1 if i == 2 else 0)
        elif self.backend.currentText() == "Google" and i:
            for name, gender in getattr(self, "genders", {}).items():
                if gender == ("FEMALE" if i == 2 else "MALE"):
                    self.voices["A"].setCurrentText(name)
                    break

    def secret(self):
        return dict(
            key=self.key.text().strip(),
            region=self.region.text().strip(),
            google=self.file,
        )

    def google_list(self):
        path = QFileDialog.getOpenFileName(
            self, "Tài khoản dịch vụ Google", "", "*.json"
        )[0]
        if path:
            self.file = path
            secret = self.secret()

            def loaded(data):
                self.genders = data
                self.load_names(sorted(data))

            locale="en-US" if self.language.currentIndex() else "vi-VN"
            self.m.run(lambda j: Google(secret).voices(locale), loaded)

    def cfg(self):
        if not self.low.value() <= self.rate.value() <= self.high.value():
            raise ValueError("Tốc độ ngoài giới hạn đã đặt.")
        return dict(
            backend=self.backend.currentText(),
            **({"native_en":True} if self.language.currentIndex() else {}),
            local_model=self.local_model.text().strip(),
            voices={k: w.currentText() for k, w in self.voices.items()},
            rate=self.rate.value(),
            pitch=self.pitch.value() if self.backend.currentText() != "Piper" else 0,
            price=self.price.value(),
            dict=self.dictionary.toPlainText(),
            low=self.low.value(),
            high=self.high.value(),
            reach=self.reach.value(),
            overlap=self.overlap.isChecked(),
            auto_sync_version=1,
            nano_steps=8 if self.nano_mode.currentIndex()==1 else 16,
            worker_counts={k:v for k,v in self.worker_counts.items() if k not in ("VieNeu-TTS","Piper")},
            edge_workers=self.worker_counts["Edge TTS"],
        )

    def restore(self, c):
        self.language.setCurrentIndex(int(bool(c.get("native_en"))))
        self.backend.setCurrentText(c["backend"])
        self.local_model.setText(c.get("local_model", ""))
        for k, w in self.voices.items():
            name = c["voices"][k]
            if w.findText(name) < 0:
                w.addItem(name)
            w.setCurrentText(name)
        for k in ("rate", "pitch", "price", "low", "high"):
            getattr(self, k).setValue(c[k])
        if not c.get("auto_sync_version") and c["high"] == 1.2:
            self.high.setValue(1.35)
        self.reach.setValue(c.get("reach", 1))
        self.overlap.setChecked(c.get("overlap", True))
        self.dictionary.setPlainText(c["dict"])
        self.nano_mode.setCurrentIndex(1 if c.get("nano_steps")==8 else 0)
        saved = c.get("worker_counts", {})
        if not isinstance(saved, dict):
            saved = {}
        for kind, default in self.worker_defaults.items():
            legacy = {"Edge TTS":"edge_workers", "VieNeu-TTS":"nano_workers"}.get(kind)
            n = saved.get(kind, c.get(legacy, default))
            self.worker_counts[kind] = n if type(n) is int and 1 <= n <= 10 else default
        from core.performance18 import current, LOCAL
        for k in LOCAL:
            self.worker_counts[k]=current()["workers"]
        self.workers.setValue(self.worker_counts[self.backend.currentText()])
        self.refresh_workers()
