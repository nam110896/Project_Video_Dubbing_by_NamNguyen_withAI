import csv, io
from core import lab, google_modes as gm, offline_nmt as nmt
from core.subtitle_manager import atomic
from core.export_names import film_from_window, film_from_transcript, available_file
from .widgets import *


class Lab(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "AI Translation Lab")
        self.source = QPlainTextEdit()
        self.source.setPlaceholderText("Nhập hoặc dán văn bản / phụ đề TXT, SRT")
        self.source.setMinimumHeight(190)
        self.source.setLineWrapMode(QPlainTextEdit.WidgetWidth)
        self.result = QPlainTextEdit()
        self.result.setReadOnly(True)
        self.result.setPlaceholderText("Bản dịch tiếng Việt sẽ xuất hiện ở đây")
        self.result.setMinimumHeight(190)
        self.original = ""
        self.source_name = ""
        self.source_ext = ".txt"
        self.doc = None
        self.page = 0
        self.discovered = False
        self.models = []
        self.language = combo(["Tự nhận diện", "Trung giản thể", "Trung phồn thể", "Nhật", "Anh", "Hàn", "Việt"])
        self.model = combo([gm.FREE, nmt.NAME, gm.CLOUD, lab.q.NAME])
        self.model.setEditable(True)
        self.model.setMinimumWidth(240)
        row(self.box, label("Dịch bằng"), self.model, btn("Dò model cục bộ", self.detect))
        model_hint = label("Google Web miễn phí gửi lời thoại qua Internet khi bấm Dịch (không chính thức, có thể giới hạn). NMT miễn phí chạy offline, hãy chọn ngôn ngữ nguồn. Google Cloud có thể tính phí.")
        self.box.addWidget(model_hint)

        panes = QHBoxLayout()
        left, right = QVBoxLayout(), QVBoxLayout()
        row(left, label("Ngôn ngữ nguồn"), self.language)
        left.addWidget(self.source)
        row(left, btn("Nhập TXT / SRT", self.load), btn("Từ Biên tập", self.from_editor), btn("Xóa", self.clear_source))
        right.addWidget(label("Tiếng Việt"))
        right.addWidget(self.result)
        row(right, btn("Sao chép bản dịch", self.copy_result), btn("Xuất bản dịch", self.export), btn("Send to Editor", self.send))
        panes.addLayout(left, 1)
        panes.addLayout(right, 1)
        self.box.addLayout(panes)
        row(self.box, btn("Dịch", lambda: self.translate("all"), True),
            btn("Thử dòng chọn", lambda: self.translate("one")),
            btn("Thử lại lỗi", lambda: self.translate("retry")))
        self.note = label("Dịch từ văn bản hoặc phụ đề. Hủy tác vụ bằng Stop • Hủy.")
        self.box.addWidget(self.note)
        self.extra = QLineEdit()
        self.extra.setPlaceholderText("Thêm 1–3 model, cách nhau bằng dấu ;")
        self.secret = QLineEdit()
        self.secret.setEchoMode(QLineEdit.Password)
        self.secret.setPlaceholderText("OpenAI / Gemini / Claude • chỉ trong phiên")
        self.google_key = QLineEdit()
        self.google_key.setEchoMode(QLineEdit.Password)
        self.google_key.setPlaceholderText("Google Cloud Translation API key")
        self._cloud_session = ""
        self._cloud_loaded = False
        self._cloud_error = False
        self.cloud_status = label("")
        self.prompt = QLineEdit("Giữ tên riêng và cách xưng hô nhất quán.")
        self.batch = number(1, 100, 16, 1, 0)
        self.context = number(1024, 65536, 8192, 1024, 0)
        from PySide6.QtWidgets import QGroupBox
        self.credentials = QWidget()
        keys = QFormLayout(self.credentials)
        keys.addRow("Google Cloud", self.google_key)
        actions = QHBoxLayout()
        actions.addWidget(btn("Lưu khóa", lambda: self.save_cloud(self.google_key)))
        actions.addWidget(btn("Quên khóa", lambda: self.forget_cloud(self.google_key)))
        keys.addRow(actions)
        keys.addRow(self.cloud_status)
        keys.addRow("API khác", self.secret)
        self.box.addWidget(self.credentials)
        self.advanced = QGroupBox("So sánh model và thiết lập nâng cao")
        self.advanced.setCheckable(True)
        self.advanced.setChecked(False)
        self.box.addWidget(self.advanced)
        advanced_layout = QVBoxLayout(self.advanced)
        self.advanced_body = QWidget()
        advanced_layout.addWidget(self.advanced_body)
        body = QVBoxLayout(self.advanced_body)
        inputs = QFormLayout()
        inputs.addRow("So sánh", self.extra)
        inputs.addRow("Chỉ dẫn model", self.prompt)
        body.addLayout(inputs)
        row(body, btn("+ So sánh", self.append), label("Câu / nhóm"), self.batch, label("Context"), self.context)
        row(body, btn("So sánh tất cả", lambda: self.translate("compare")),
            btn("So sánh Google • 10 câu đầu", lambda: self.google_mode("sample")))
        self.table = QTableWidget()
        self.table.setMinimumHeight(210)
        self.table.itemChanged.connect(self.edit)
        body.addWidget(self.table)
        row(body, btn("‹", lambda: self.turn(-1)), btn("Đọc / tiếp tục", self.refresh),
            btn("›", lambda: self.turn(1)), btn("Chọn ô dịch", self.choose),
            btn("Chọn cả cột", lambda: self.choose(True)), btn("Chấm 1–5", self.rate),
            btn("CSV so sánh", lambda: self.export(True)))
        self.advanced.toggled.connect(self.advanced_body.setVisible)
        self.advanced_body.hide()
        self.model.currentTextChanged.connect(self.show_credentials)
        self.extra.textChanged.connect(self.show_credentials)
        self.model.currentTextChanged.connect(lambda *_: self.refresh())
        self.language.currentTextChanged.connect(lambda *_: self.refresh())
        self.source.textChanged.connect(self.source_changed)
        self.show_credentials()

    def cloud_value(self, field):
        return field.text().strip() or self._cloud_session

    def cloud_refresh(self, field):
        if not self._cloud_loaded and not getattr(self.m,"background30",False):
            try:
                self._cloud_session = gm.translation_credential()
            except (OSError, ValueError):
                self._cloud_error = True
            self._cloud_loaded = True
        for w in (self.google_key, field):
            w.setPlaceholderText("*****" if self._cloud_session else "Google Cloud Translation API key")
        self.cloud_status.setText(self.cloud_message())

    def cloud_message(self):
        if self._cloud_error:
            return "Không truy cập được kho khóa Windows. Khóa mới chỉ dùng trong phiên này."
        return "Đã lưu khóa trên Windows" if self._cloud_session else "Khóa sẽ được lưu trên Windows khi xác nhận dịch."

    def save_cloud(self, field):
        raw = field.text().strip()
        if not raw and self._cloud_session:
            return True
        try:
            gm.validate_key(raw)
        except ValueError as exc:
            self.m.info(str(exc))
            return False
        try:
            gm.translation_credential("save", raw)
            self._cloud_error = False
        except (OSError, ValueError):
            self._cloud_error = True
            self.m.info(self.cloud_message())
        self._cloud_loaded = True
        self._cloud_session = raw
        field.clear()
        self.google_key.clear()
        self.cloud_refresh(field)
        return True

    def forget_cloud(self, field):
        if not self.m.ask("Xóa khóa Google Cloud Translation đã lưu trên máy này?"):
            return
        try:
            gm.translation_credential("delete")
        except OSError:
            self.m.info("Không xóa được khóa khỏi Windows. Hãy kiểm tra Credential Manager.")
            return
        self._cloud_loaded = True
        self._cloud_error = False
        self._cloud_session = ""
        self.google_key.clear()
        field.clear()
        self.cloud_refresh(field)

    def show_credentials(self, *_):
        providers = [self.model.currentText(), *self.extra.text().split(";")]
        if any(p.strip() == gm.CLOUD for p in providers):
            self.cloud_refresh(self.google_key)
        self.credentials.setVisible(any(p.strip() == gm.CLOUD or p.strip().startswith(("OpenAI/", "Gemini/", "Claude/")) for p in providers))

    def source_changed(self):
        self.result.clear()
        self.doc = None
        self.table.setRowCount(0)

    def clear_source(self):
        if self.raw() and not self.m.ask("Xóa nội dung đang nhập? Văn bản đã lưu trong dự án vẫn được lưu trước khi xóa."):
            return
        if self.m.workspace.flush(True):
            self.original = ""
            self.source_name = ""
            self.source_ext = ".txt"
            self.source.clear()

    def copy_result(self):
        values = self.best()
        QApplication.clipboard().setText(self.doc.render(values))

    def update_preview(self):
        if not self.doc:
            self.result.clear()
            return
        values = {r["id"]: self.values[-1].get(r["id"], ("", 0))[0] or self.values[0].get(r["id"], ("", 0))[0] for r in self.doc.rows}
        if not any(values.values()):
            self.result.clear()
            return
        if all(values.values()):
            try:
                self.result.setPlainText(self.doc.render(values))
                return
            except ValueError:
                pass
        self.result.setPlainText("\n".join(values[r["id"]] or "[Chưa dịch]" for r in self.doc.rows))

    def config(self):
        return dict(
            model=self.model.currentText(),
            extra=self.extra.text(),
            language=self.language.currentText(),
            batch=int(self.batch.value()),
            context=int(self.context.value()),
            prompt=self.prompt.text(),
        )

    def options(self):
        return {k: v for k, v in self.config().items() if k not in ("extra", "model")}

    def restore(self, c):
        self.model.setCurrentText(c["model"])
        self.extra.setText(c["extra"])
        self.language.setCurrentText(c["language"])
        self.batch.setValue(c["batch"])
        self.context.setValue(c["context"])
        self.prompt.setText(c["prompt"])

    def raw(self):
        s = self.source.toPlainText()
        return (
            self.original
            if s == self.original.replace("\r\n", "\n").replace("\r", "\n")
            else s
        )

    def load(self):
        p = QFileDialog.getOpenFileName(self, "Phụ đề", "", "TXT / SRT (*.srt *.txt)")[
            0
        ]
        if p:
            if self.set_text(Path(p).read_bytes().decode("utf-8-sig")):
                self.source_name = film_from_transcript(p)
                self.source_ext = Path(p).suffix.lower()

    def from_editor(self):
        from core.subtitle_manager import stamp

        accepted = self.set_text(
            "".join(
                f"{r['id']}\n{stamp(r['start'])} --> {stamp(r['end'])}\n[Vai {r['speaker']}] {r['text']}\n\n"
                for r in self.m.editor.rows()
            )
        )

        if accepted:
            self.source_name = ""
            self.source_ext = ".txt"
        return accepted

    def set_text(self, s):
        if self.raw() and not self.m.ask("Lưu nguồn cũ vào dự án và mở nội dung mới?"):
            return
        if not self.m.workspace.flush(True):
            return
        self.original = s
        self.source.setPlainText(s)
        self.page = 0
        self.refresh(True)
        return True

    def detect(self):
        self.discovered = True

        def done(names):
            for w in [self.model, self.m.deep_model]:
                for name in names:
                    if w.findText(name) < 0:
                        w.addItem(name)
            self.note.setText(
                f"Tìm thấy {len(names)} model từ Ollama và llama.cpp. Qwen tích hợp cần cài tệp GGUF trong Cài AI."
            )

        self.m.run(lab.discover, done)

    def append(self):
        self.extra.setText(
            (self.extra.text() + ";" + self.model.currentText()).strip(";")
        )

    def refresh(self, strict=False):
        try:
            self.doc = lab.Document(self.raw())
        except ValueError:
            self.doc = None
            self.table.setRowCount(0)
            self.result.clear()
            if strict:
                raise
            return
        self.home = self.m.workspace.home
        self.models = list(
            dict.fromkeys(
                [self.model.currentText().strip()]
                + [s.strip() for s in self.extra.text().split(";") if s.strip()]
            )
        )[:4]
        self.keys = [lab.result_key(x, self.options()) for x in self.models] + ["@best"]
        self.values = [lab.fetch(self.home, self.doc.key, k) for k in self.keys]
        self.turn(0)

    def turn(self, step):
        if not self.doc:
            return
        rows = self.doc.rows
        self.page = max(0, min(self.page + step, (len(rows) - 1) // 150))
        t = self.table
        t.blockSignals(True)
        t.clear()
        t.setColumnCount(3 + len(self.models))
        t.setHorizontalHeaderLabels(["ID", "Gốc", *self.models, "Đã chọn"])
        t.setColumnWidth(0, 60)
        for k in range(1, t.columnCount()):
            t.setColumnWidth(k, 225)
        self.visible = rows[self.page * 150 : self.page * 150 + 150]
        t.setRowCount(len(self.visible))
        for i, r in enumerate(self.visible):
            n = r["id"]
            for k, v in enumerate(
                [str(n), r["text"]] + [x.get(n, ("", 0))[0] for x in self.values]
            ):
                item = QTableWidgetItem(v)
                if k < 2:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                else:
                    item.setToolTip(
                        "Điểm • " + str(self.values[k - 2].get(n, ("", 0))[1])
                    )
                t.setItem(i, k, item)
        t.blockSignals(False)
        self.update_preview()
        self.note.setText(
            f"Trang {self.page + 1} / {(len(rows) + 149) // 150} • {len(rows)} câu • Đã dịch "
            + " / ".join(
                str(sum(bool(x[0]) for x in v.values())) for v in self.values[:-1]
            )
            + " • Hủy để dừng"
        )

    def edit(self, item):
        k = item.column() - 2
        if k < 0:
            return
        n = self.visible[item.row()]["id"]
        self.update_values(k, {n: (item.text(), 0)})

    def update_values(self, k, vals):
        lab.write(self.home, self.doc.key, self.keys[k], vals)
        self.values[k].update(vals)
        self.update_preview()

    def selected(self):
        i = self.table.currentRow()
        k = self.table.currentColumn() - 2
        if i < 0 or not 0 <= k < len(self.models):
            raise ValueError("Chọn ô của model.")
        return self.visible[i]["id"], k

    def choose(self, all_rows=False):
        n, k = self.selected()
        self.update_values(
            -1,
            {i: v for i, v in self.values[k].items() if v[0] and (all_rows or i == n)},
        )
        self.turn(0)

    def rate(self):
        n, k = self.selected()
        score, ok = QInputDialog.getInt(self, "Đánh giá", "Điểm", 5, 1, 5)
        if ok:
            if n not in self.values[k]:
                raise ValueError("Ô chưa có bản dịch.")
            self.update_values(k, {n: (self.values[k][n][0], score)})
            self.turn(0)

    def google_mode(self, mode):
        sample = mode == "sample"
        if sample:
            self.advanced.setChecked(True)
        self.model.setCurrentText(gm.FREE if sample else mode)
        self.extra.setText(gm.CLOUD if sample else "")
        self.page = 0
        self.refresh()
        if sample:
            self.translate("sample")
        else:
            self.note.setText(
                f"{mode} • Translate dịch dòng chọn, Translate All dịch các câu còn thiếu."
            )

    def translate(self, mode, saved_only=None):
        if not self.m.workspace.flush(True):
            return
        i = self.table.currentRow()
        self.refresh(True)
        if mode in ("one", "compare", "sample"):
            self.advanced.setChecked(True)
        if (
            len(
                set(
                    [self.model.currentText()]
                    + [x.strip() for x in self.extra.text().split(";") if x.strip()]
                )
            )
            > 4
        ):
            raise ValueError("Chọn tối đa bốn model.")
        models = self.models if mode in ("compare", "sample") else self.models[:1]
        if mode == "compare" and len(models) < 2:
            raise ValueError("Chọn 2–4 model.")
        cfg = self.options()
        home = self.home
        doc = self.doc
        only = None
        if mode == "one":
            only = {self.visible[min(len(self.visible) - 1, max(i, 0))]["id"]}
        if mode == "retry":
            only = {n for n, v in self.values[0].items() if v[1] < 0}
        if mode == "sample":
            only = {r["id"] for r in doc.rows[:10]}
        if saved_only is not None:only=set(saved_only)
        if gm.CLOUD in models:
            self.cloud_refresh(self.google_key)
        cloud_key = self.cloud_value(self.google_key)
        notices = []
        for k, model in enumerate(models):
            if model != gm.CLOUD:
                continue
            todo = [
                r
                for r in doc.rows
                if (only is None or r["id"] in only)
                and not self.values[k].get(r["id"], ("", 0))[0]
            ]
            if not todo:
                continue
            gm.validate_key(cloud_key)
            detail = "Có thể tính phí kể cả khi dừng. App không biết hạn mức còn lại."
            notices.append(
                f"{model} • {len(todo):,} câu, {sum(len(r['text']) for r in todo):,} ký tự. {detail}"
            )
        if notices and not self.m.ask(
            "\n\n".join(notices + ["Gửi lời thoại đến Google để dịch sang tiếng Việt?"])
        ):
            return
        if notices and not self.save_cloud(self.google_key):
            return
        key = self.secret.text()
        if any(x.startswith(("Claude/", "Gemini/", "OpenAI/")) for x in models):
            if (
                not key
                or len(
                    {
                        x.split("/")[0]
                        for x in models
                        if x.startswith(("Claude/", "Gemini/", "OpenAI/"))
                    }
                )
                > 1
            ):
                raise ValueError("Nhập khóa cho một nhà cung cấp mỗi lượt.")
            if not self.m.ask(
                "Gửi phụ đề và ngữ cảnh đến API đã chọn? Có thể phát sinh phí."
            ):
                return

        def work(j):
            failures = 0
            errors = []
            for x in models:
                j.check()
                token = cloud_key if x == gm.CLOUD else "" if x == gm.FREE else key
                try:
                    failures += lab.run(home, doc, x, cfg, j, token, only)
                except ValueError as exc:
                    if x not in (*gm.MODES, nmt.NAME):
                        raise
                    errors.append(str(exc))
            j.keep_pending=bool(failures or errors)
            return failures, errors

        def done(result):
            n, errors = result
            self.refresh()
            if errors:
                self.note.setWordWrap(True)
                self.note.setText(" | ".join(errors))
                self.m.status.setText("Dịch chưa hoàn tất • xem thông báo trong AI Translation Lab")
                self.m.bar.setValue(round(100 * sum(bool(v[0]) for v in self.values[0].values()) / len(self.doc.rows)))
                return
            if n:
                self.m.info(
                    f"{n} câu chưa dịch được. Kiểm tra model và dùng Retry Failed."
                )

        self.m.run(work, done,stage="lab",args=dict(mode=mode,only=list(only) if only is not None else None))

    def best(self):
        self.refresh(True)
        return {
            r["id"]: self.values[-1].get(r["id"], ("", 0))[0]
            or self.values[0].get(r["id"], ("", 0))[0]
            for r in self.doc.rows
        }

    def export(self, csvmode=False):
        values = self.best()
        if csvmode:
            f = io.StringIO()
            w = csv.writer(f)
            w.writerow(["ID", "Gốc", "Model", "Dịch", "Điểm", "Đã chọn"])
            for r in self.doc.rows:
                n = r["id"]
                for k, name in enumerate(self.models):
                    rowdata = [
                        n,
                        r["text"],
                        name,
                        *self.values[k].get(n, ("", 0)),
                        values[n],
                    ]
                    w.writerow(
                        [
                            "'" + x
                            if isinstance(x, str) and x.startswith(("=", "+", "-", "@"))
                            else x
                            for x in rowdata
                        ]
                    )
            text = "\ufeff" + f.getvalue()
        else:
            text = self.doc.render(values)
        ext = ".csv" if csvmode else self.source_ext
        name = film_from_window(self.m, self.source_name or "video")
        proposed = name + ("_translation_comparison" if csvmode else "_transcript") + ext
        p = QFileDialog.getSaveFileName(
            self,
            "Xuất bản dịch",
            str(available_file(Path(self.m.output.path.text()) / proposed)),
            "CSV (*.csv)" if csvmode else "TXT / SRT (*.txt *.srt)",
        )[0]
        if p:
            if Path(p).exists():
                raise ValueError("Chọn tên mới để bảo toàn tệp cũ.")
            store.fresh(p)
            atomic(p, text)
            store.remember(p)

    def send(self):
        values = self.best()
        if all(r["start"] is None for r in self.doc.rows):
            from core.no_ids import update

            self.doc.render(values)
            self.m.workspace.send(
                update(
                    "\n".join(values[r["id"]] for r in self.doc.rows),
                    self.m.editor.rows(),
                )
            )
            return
        self.m.workspace.send(self.doc.editor(values))
