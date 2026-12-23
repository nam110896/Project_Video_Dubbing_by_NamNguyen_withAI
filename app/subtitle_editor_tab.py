from core.export_names import film_from_window, available_file
from .widgets import *
from core.subtitle_manager import cue, seconds, stamp, read_srt, srt, validate


class SubtitleTable(QTableWidget):
    delete_rows = Signal()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Delete and self.state() != QAbstractItemView.EditingState:
            self.delete_rows.emit()
            e.accept()
            return
        super().keyPressEvent(e)


class Editor(Page):
    def __init__(self, m):
        super().__init__(m)
        title(self.box, "03   Kiểm tra lời thoại")
        self.source310=label("")
        self.source310.setTextFormat(Qt.PlainText)
        self.source310.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.box.addWidget(self.source310)
        from . import import310
        from core import transcript310 as tr
        row(self.box,btn("Video ↗",lambda:folder(Path(m.require()["path"]).parent)),
            btn("Transcript ↗",lambda:folder(tr.directory(m)) if m.require() else None),
            btn("Bản gốc",lambda:import310.source(self)),
            btn("So sánh bản dịch",lambda:import310.compare(self)),
            btn("Kiểm tra đồng bộ",lambda:import310.preview(self,self.rows(),self.source310.text(),"Timeline") if self.rows() else m.info("Chưa có transcript.")))
        from .ai_manager import settings

        self.batch = combo(["50", "25", "12"])
        self.batch.setCurrentText(settings().value("Batch202", "50", type=str))
        self.batch.currentTextChanged.connect(
            lambda s: settings().setValue("Batch202", s)
        )
        self.batch.setToolTip(
            "Áp dụng cho Qwen3 và Auto Process. Tự chia nhỏ nếu nội dung dài hoặc AI trả thiếu."
        )
        self.vietcheck = QCheckBox(
            "VietCheck v3 • Qwen3 dùng ngữ cảnh 3 câu trước và sau, giữ mốc gốc, lọc trùng trong 5 giây"
        )
        self.vietcheck.setChecked(settings().value("VietCheck204", True, type=bool))
        self.vietcheck.toggled.connect(
            lambda on: settings().setValue("VietCheck204", on)
        )
        self.box.addWidget(self.vietcheck)
        self.undo_button = btn("Hoàn tác", self.undo_review)
        self.undo_button.setEnabled(False)
        row(
            self.box,
            btn("AI miễn phí • Qwen3", self.local_ai, True),
            btn("Duyệt bằng GPT", self.gpt),
            btn("Test API GPT", self.check_key),
            btn("Lọc ngoại tuyến", self.review),
            self.undo_button,
        )
        self.receipt = label("Bảng hiện tại • Chưa áp dụng duyệt GPT")
        row(
            self.box,
            self.receipt,
            label("Qwen3 • dòng/lượt"),
            self.batch,
        )
        row(
            self.box,
            btn("Lọc chính xác", lambda: self.apply_rules(0)),
            btn("Lọc tích cực", lambda: self.apply_rules(1)),
            btn("Sửa tệp lọc", self.edit_rules),
        )
        self.history = []
        self.snapshot = None
        from core.user_filters import paths

        try:
            paths()
        except ValueError as exc:
            self.receipt.setText(str(exc))
        self.names = ""
        self.video_check = QCheckBox("Đối chiếu video")
        self.video_check.setChecked(True)
        self.video_check.setToolTip(
            "So sánh nét chữ và đọc lại các câu khó trong vùng phụ đề đã chọn. Bỏ chọn để duyệt nhanh chỉ bằng chữ."
        )
        self.hide_titles = QCheckBox("Bỏ tiêu đề tập lặp lại")
        self.hide_titles.setChecked(True)
        row(
            self.box,
            self.video_check,
            self.hide_titles,
            btn("Tên riêng", self.edit_names),
        )
        self.extend = QCheckBox("Chừa thêm thời gian cho âm cuối nhỏ dần")
        self.extend.setChecked(True)
        self.clean_button = btn("Thanh lọc", self.cleanup)
        self.clean_button.setStyleSheet("QPushButton{background:#148044;color:white;font-weight:bold} QPushButton:hover{background:#169552}")
        row(self.box, self.clean_button, btn("Rà Soát OCR",self.yellow_review),self.extend)
        self.find = QLineEdit()
        self.find.setPlaceholderText("Lọc nhanh theo lời thoại")
        self.find.setClearButtonEnabled(True)
        row(self.box, self.find, btn("Tìm và thay thế…", self.replace))
        self.find.textChanged.connect(self.search)
        t = self.table = SubtitleTable(0, 7)
        t.setSelectionMode(QAbstractItemView.ExtendedSelection)
        t.setStyleSheet("QTableWidget::item:selected {background:#235eca;color:white;}")
        self.multi = QCheckBox("Chọn nhiều")
        self.multi.toggled.connect(self.mode_changed)
        self.remove_btn = btn("Xóa đã chọn (0)", self.delete_selected)
        self.remove_btn.setEnabled(False)
        row(
            self.box,
            self.multi,
            btn("Chọn hết dòng hiện", t.selectAll),
            btn("Bỏ chọn", t.clearSelection),
            self.remove_btn,
        )
        t.delete_rows.connect(self.delete_selected)
        t.setHorizontalHeaderLabels(
            ["STT", "Bắt đầu", "Kết thúc", "Lời thoại", "OCR", "Vai", "Trạng thái"]
        )
        t.verticalHeader().hide()
        t.setSelectionBehavior(QAbstractItemView.SelectRows)
        t.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        t.horizontalHeader().setMinimumSectionSize(35)
        for k, w in enumerate([60, 112, 112, 170, 54, 55, 97]):
            t.setColumnWidth(k, w)
        t.setMinimumHeight(230)
        from .editor35 import install
        install(self)
        t.itemChanged.connect(self.changed)
        t.itemSelectionChanged.connect(self.selection_changed)
        self.total317 = label("0 / 0")
        row(self.box, label("Đang hiện / Tổng số dòng"), self.total317, self.filter_note, self.clear_filter)
        row(self.box, self.edited_note, self.edited_button)
        self.box.addWidget(t, 1)
        row(
            self.box,
            btn("Thêm", self.add),
            btn("Gộp", lambda: self.modify("merge")),
            btn("Tách", lambda: self.modify("split")),
            btn("Xem đoạn", lambda: self.jump(True)),
        )
        row(
            self.box,
            btn("Nhập Transcript", self.load),
            btn("Xuất TXT", self.write_txt),
            btn("AI TXT • VietCheck v6", self.chat_txt, True),
        )
        row(
            self.box,
            btn("Dán transcript",lambda:import310.load(self,True)),
            btn("Xuất SRT", self.write),
            btn("Duyệt chọn", lambda: self.approve(False)),
            btn("Duyệt tất cả", lambda: self.approve(True)),
        )
        row(
            self.box,
            btn("Dịch thuật", self.translate, True),
            btn("Lưu dự án", m.save),
            btn("Tạo giọng AI", lambda: m.generate(False), True),
            btn("Tạo thẳng MP4", lambda: m.generate(False, direct_mp4=True), True),
        )
        self.box.addWidget(
            label(
                "Dòng màu vàng cần duyệt. Nhấp đúp để sửa. Chọn vai A, B hoặc C. Di chuột lên lời thoại để xem chữ OCR ban đầu."
            )
        )

    def advanced_mp4(self):
        from .review33 import Advanced
        self.m.require()
        d = Advanced(self)
        accepted = d.exec()
        d.deleteLater()
        if accepted:
            self.m.generate(False,direct_mp4=True)

    def yellow_review(self):
        from .review33 import Details
        self.m.require()
        d = Details(self,self.rows())
        d.exec()
        d.deleteLater()

    def edit_rules(self):
        from .filter_dialog import edit

        edit(self)

    def apply_rules(self, mode):
        from core.user_filters import matches

        rows = self.rows()
        if not rows:
            raise ValueError("Chưa có phụ đề.")
        ids = matches(rows, mode)
        name = ("Lọc chính xác", "Lọc tích cực")[mode]
        if not ids:
            self.receipt.setText(name + " • Không có dòng khớp trong bảng.")
            return
        if len(ids) == len(rows) and not self.m.ask(
            f"Tất cả {len(rows)} dòng đều khớp. Xóa toàn bộ bảng?"
        ):
            return
        self.remove_rows(rows, ids, name)

    def mode_changed(self, on):
        self.table.setSelectionMode(
            QAbstractItemView.MultiSelection
            if on
            else QAbstractItemView.ExtendedSelection
        )

    def selection_changed(self):
        n = len(self.selected())
        self.remove_btn.setEnabled(n > 0)
        self.remove_btn.setText(f"Xóa đã chọn ({n})")
        if n == 1:
            self.jump()

    def delete_selected(self):
        ids = self.selected()
        if not ids:
            return
        self.remove_rows(self.rows(), ids, "Xóa thủ công")

    def remove_rows(self, rows, ids, source):
        removed = set(ids)
        kept = [r for i, r in enumerate(rows) if i not in removed]
        stack = self.history + ([self.snapshot] if self.snapshot else [])
        self.fill(kept)
        self.history = stack[-9:]
        self.snapshot = rows
        self.undo_button.setEnabled(True)
        note = f"{source} • Đã xóa {len(removed)} dòng • Còn {len(kept)} dòng • Hoàn tác để khôi phục"
        self.receipt.setText(note)
        self.m.status.setText(note)
        if kept:
            i = min(ids[0], len(kept) - 1)
            if not self.table.isRowHidden(i):
                self.table.scrollToItem(self.table.item(i, 3))

    def remove_noise(self):
        from core.noise import proposals

        rows = self.rows()
        validate(rows, self.m.require()["duration"])
        self.suggest(rows, proposals(rows), "Lọc link và chữ rác")

    def translate(self, language=None):
        from .translate_dialog import open_translation

        if language is None:
            from core.chinese import LANGS

            lang = self.m.ocr.engine.currentText()
            from core.translate import LANG
            detected=lang.split(" •")[0]
            if detected in LANG:language=detected
            if lang.startswith("Việt"):language="Việt"
            if lang in LANGS:
                language = lang
        open_translation(self, language)

    def cleanup(self):
        from .cleaning302_ui import preview
        preview(self)

    def edit_names(self):
        from core.context_review import parse_names

        text, ok = QInputDialog.getMultiLineText(
            self,
            "Tên riêng và cách viết",
            "Mỗi dòng nhập một cặp chữ sai = chữ đúng. Ví dụ Hơnge = Hanae. Lưu dự án để giữ danh sách.",
            self.names,
        )
        if ok:
            parse_names(text)
            self.names = text

    def review(self):
        from core.context_review import review, parse_names

        rows = self.rows()
        validate(rows, self.m.require()["duration"])

        def done(groups):
            self.suggest(rows, groups, "Ngoại tuyến")

        video = self.m.require() if self.video_check.isChecked() else None
        roi = self.m.importer.selected_roi() if video else None
        names = parse_names(self.names)
        titles = self.hide_titles.isChecked()
        self.m.run(lambda job: review(rows, job, video, roi, names, titles), done,stage="check",preparation=video is None)

    def local_ai(self):
        from .ai_manager import refresh

        refresh(self)

    def check_key(self):
        from .gpt_dialog import GPTDialog

        d = GPTDialog(self, [], "")
        d.exec()
        d.key.clear()
        d.deleteLater()

    def gpt(self):
        from .gpt_dialog import GPTDialog
        from core.gpt_review import online

        rows = self.rows()
        v = self.m.require()
        validate(rows, v["duration"])
        d = GPTDialog(self, rows, self.names)
        accepted = d.exec()
        key = d.key.text().strip()
        d.key.clear()
        groups = d.groups
        images = d.images.isChecked()
        d.deleteLater()
        if not accepted:
            return
        if groups is not None:
            self.suggest(rows, groups, "ChatGPT • Nhập kết quả")
            return
        roi = self.m.importer.selected_roi() if images else None
        names = self.names
        self.m.run(
            lambda j: online(rows, names, key, j, v if images else None, roi),
            lambda result: self.suggest(rows, result, "OpenAI API • GPT"),stage="gpt",args=dict(images=images),
        )

    def suggest(self, rows, groups, source, selected=None):
        from .review_dialog import Review
        if source == "Thanh lọc":
            from .review33 import Details
            dialog = Details(self,rows,groups)
            dialog.exec()
            dialog.deleteLater()
            return

        dialog = Review(
            self,
            groups,
            viet_txt=source.startswith("VietCheck TXT"),
            cautious=source.startswith(("AI cục bộ", "VietCheck TXT","Rà soát nghi vấn")),
        )
        dialog.setWindowTitle("Kiểm tra đề xuất • " + source)
        reviewed = source.startswith(("AI cục bộ", "ChatGPT", "OpenAI API"))
        if dialog.changed and not dialog.exec():
            dialog.deleteLater()
            return
        final = dialog.result_rows if dialog.changed else rows
        before = len(final)
        if reviewed and not (
            source.startswith("AI cục bộ") and self.vietcheck.isChecked()
        ):
            from core.transcript_cleanup import after_review

            if selected is not None:
                remaining = [
                    n
                    for n, (_, b) in enumerate(groups)
                    if b is not None or not dialog.checked(n)
                ]
                selected = {i for i, n in enumerate(remaining) if n in selected}
            final = after_review(final, selected)
        if not dialog.changed and final == rows:
            self.m.info("Không có đề xuất mới hoặc dòng trùng cần gộp.")
        else:
            applied = sum(dialog.checked(i) for i in dialog.changed)
            self.fill(final)
            if reviewed or source.startswith("VietCheck TXT"):
                try:
                    from core.cleaning302 import learned
                    learned(rows,final,str(self.m.workspace.home.name))
                except Exception as exc:
                    self.m.status.setText("Đã sửa bảng • Không ghi được dữ liệu học: "+str(exc))
            self.snapshot = rows
            self.undo_button.setEnabled(True)
            message = f"{source} • Áp dụng {applied} đề xuất • {len(rows)} → {len(final)} dòng • Tự lọc {before - len(final)}"
            if source.startswith("VietCheck TXT") and len(rows) > len(final):
                message = f"VietCheck • Đã bỏ {len(rows) - len(final)} dòng và giọng AI tương ứng • Giữ mốc {len(final)} dòng"
            self.receipt.setText(message + " • Xuất SRT để lưu bảng này")
            self.m.status.setText(message)
        dialog.deleteLater()
        return True

    def undo_review(self):
        if self.snapshot and self.m.ask(
            "Khôi phục bảng trước thay đổi gần nhất? Các chỉnh sửa sau đó cũng sẽ được hoàn tác."
        ):
            stack = self.history
            self.fill(self.snapshot)
            if stack:
                self.snapshot = stack.pop()
                self.history = stack
                self.undo_button.setEnabled(True)

    def selected(self):
        return sorted(
            x.row()
            for x in self.table.selectionModel().selectedRows()
            if not self.table.isRowHidden(x.row())
        )

    def index(self):
        if self.table.currentRow() < 0:
            raise ValueError("Chọn một dòng.")
        return self.table.currentRow()

    def paste_text(self):
        from core.no_ids import update

        text, ok = QInputDialog.getMultiLineText(
            self,
            "Cập nhật không ID",
            "Dán một câu mỗi dòng theo thứ tự bảng, hoặc từng dòng có mốc bắt đầu --> kết thúc | lời thoại.",
        )
        if ok:
            rows = update(text, self.rows())
            validate(rows, self.m.require()["duration"])
            self.m.workspace.send(rows)

    def fill(self, rows):
        from core.no_ids import index_rows

        rows = index_rows([dict(r) for r in rows])
        if hasattr(self.m, "workspace"):
            self.m.workspace.mark()
        self.receipt.setText(
            f"Bảng hiện tại • {len(rows)} dòng • Chưa ghi nhận duyệt GPT trong phiên này"
        )
        self.history = []
        self.snapshot = None
        self.edited_ids = []
        self.undo_button.setEnabled(False)
        t = self.table
        t.blockSignals(True)
        t.setRowCount(0)
        t.setRowCount(len(rows))
        for i, r in enumerate(rows):
            for k, s in enumerate(
                [
                    str(i + 1),
                    stamp(r["start"]),
                    stamp(r["end"]),
                    r["text"],
                    f"{r['confidence']:.0%}",
                    r["speaker"],
                    "Đã duyệt" if r["status"] == "approved" else r.get("review", "OCR"),
                ]
            ):
                item = QTableWidgetItem(s)
                if k not in (1, 2, 3, 5):
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                if k in (1, 2) and r.get("anchor"):
                    a, b = r["anchor"]
                    item.setData(Qt.UserRole, r["anchor"] if k == 1 else r["pace"])
                    item.setToolTip(
                        f"Mốc gốc {stamp(a)} – {stamp(b)} • {r['pace']:.2f}×"
                    )
                if k == 0:
                    item.setData(Qt.UserRole + 1, r["id"])
                    if r.get("source_ids"):
                        item.setData(Qt.UserRole + 2, r["source_ids"])
                if k == 0 and r.get("bo_locked"):
                    item.setData(
                        Qt.UserRole,
                        {"bo_locked": True, "bo_mute": r.get("bo_mute", [])},
                    )
                    item.setToolTip("Giữ mốc sau khi bỏ dòng VietCheck")
                if k == 3:
                    item.setToolTip(r["original"])
                if k == 4:
                    item.setData(Qt.UserRole, r["confidence"])
                t.setItem(i, k, item)
        t.blockSignals(False)
        self.search()
        self.color()
        if self.order35:
            from .editor35 import sort_view
            sort_view(self,self.order35[0],True)

    def save_rows3110(self, rows, before, stack=None, edited=()):
        """Replace the table and save it, or put table, undo steps and notes back.

        before is what Undo returns to; stack holds the undo steps older than it.
        edited lists the IDs to point out when a filter hides them afterwards.
        """
        from .editor35 import show_filter
        shown = self.rows()
        state = (self.history, self.snapshot, self.undo_button.isEnabled(), self.receipt.text())
        if stack is None:
            stack = self.history + ([self.snapshot] if self.snapshot else [])
        bar = self.table.verticalScrollBar()
        place = bar.value()
        self.fill(rows)
        self.history, self.snapshot = stack[-9:], before
        self.undo_button.setEnabled(bool(before))
        self.edited_ids = list(edited)
        saved = self.m.workspace.flush(True)
        if not saved:
            self.fill(shown)
            self.history, self.snapshot = state[:2]
            self.undo_button.setEnabled(state[2])
            self.receipt.setText(state[3])
        show_filter(self)
        bar.setValue(place)
        return bool(saved)

    def rows(self):
        t = self.table
        out = []
        for i in range(t.rowCount()):
            _, a, b, txt, _, role, status = [t.item(i, k).text() for k in range(7)]
            if role not in ["A", "B", "C"]:
                raise ValueError(f"Dòng {i + 1} cần vai A, B hoặc C.")
            r = cue(
                seconds(a),
                seconds(b),
                txt,
                t.item(i, 4).data(Qt.UserRole),
                role,
                status == "Đã duyệt",
            )
            r["id"] = t.item(i, 0).data(Qt.UserRole + 1)
            sources = t.item(i, 0).data(Qt.UserRole + 2)
            if sources:
                r["source_ids"] = sources
            if status.startswith("Needs Review"):
                r["review"] = status
            r["original"] = t.item(i, 3).toolTip()
            lock = t.item(i, 0).data(Qt.UserRole)
            if lock:
                r.update(lock)
            anchor = t.item(i, 1).data(Qt.UserRole)
            if anchor:
                r.update(anchor=anchor, pace=t.item(i, 2).data(Qt.UserRole))
            out.append(r)
        return out

    def changed(self, item):
        if item.column() in (1, 2):
            self.table.blockSignals(True)
            for col in (1, 2):
                cell = self.table.item(item.row(), col)
                cell.setData(Qt.UserRole, None)
                cell.setToolTip("")
            self.table.blockSignals(False)
        if item.column() in (1, 2, 3, 5):
            self.table.item(item.row(), 6).setText("Sửa")
            self.color(item.row())

    def color(self, only=None):
        t = self.table
        t.blockSignals(True)
        for i in range(t.rowCount()) if only is None else [only]:
            low = (
                t.item(i, 4).data(Qt.UserRole) < self.m.ocr.conf.value()
                and t.item(i, 6).text() != "Đã duyệt"
            )
            t.item(i, 3).setBackground(QColor("#72501c" if low else "#172335"))
        t.blockSignals(False)

    def search(self, *args):
        from .editor35 import visible
        self.table.clearSelection()
        self.selection_changed()
        for i in range(self.table.rowCount()):
            self.table.setRowHidden(
                i,
                self.find.text().casefold()
                not in self.table.item(i, 3).text().casefold() or not visible(self,i),
            )

        total = self.table.rowCount()
        shown = sum(not self.table.isRowHidden(i) for i in range(total))
        self.total317.setText(f"{shown} / {total}")
        from .editor35 import show_filter
        show_filter(self)

    def replace(self):
        from .editor35 import open_replace
        open_replace(self)

    def jump(self, play=False):
        i = self.table.currentRow()
        if i < 0:
            return
        try:
            a, b = [seconds(self.table.item(i, k).text()) for k in (1, 2)]
        except ValueError:
            return
        p = self.m.player
        p.scrub(round(a * 1000))
        p.stop_at = round(b * 1000) if play else None
        if play:
            p.start_play()

    def add(self):
        d = self.m.require()["duration"]
        a = min(self.m.now(), max(0, d - 0.1))
        rows = self.rows() + [cue(a, min(d, a + 3), "Lời thoại")]
        self.fill(sorted(rows, key=lambda r: r["start"]))

    def modify(self, mode):
        from .editor35 import reordered
        rows = self.rows()
        i = self.index()
        previous = rows.copy()
        ids = sorted(self.selected()) or [i]
        if mode == "merge":
            if len(ids) == 1:
                if reordered(self) or self.find.text() or self.limit35.currentIndex():
                    raise ValueError("Khi sắp xếp hoặc lọc, hãy chọn rõ các dòng liên tiếp cần gộp.")
                ids.append(i + 1)
            if ids != list(range(ids[0], ids[-1] + 1)) or ids[-1] >= len(rows):
                raise ValueError("Chọn các dòng liên tiếp.")
            group = [rows[k] for k in ids]
            r = cue(
                group[0]["start"],
                max(x["end"] for x in group),
                " ".join(x["text"] for x in group),
                min(x["confidence"] for x in group),
                group[0]["speaker"],
            )
            r["original"] = " ".join(x["original"] for x in group)
            r["id"] = group[0]["id"]
            r["source_ids"] = [n for x in group for n in x.get("source_ids", [x["id"]])]
            rows[ids[0] : ids[-1] + 1] = [r]
        else:
            r = rows[i]
            words = r["text"].split()
            if len(words) < 2:
                raise ValueError("Cần ít nhất hai từ.")
            n, ok = QInputDialog.getInt(
                self, "Tách dòng", "Tách sau từ thứ", len(words) // 2, 1, len(words) - 1
            )
            if not ok:
                return
            mid = round(r["start"] + (r["end"] - r["start"]) * n / len(words), 3)
            rows[i : i + 1] = [
                dict(r, end=mid, text=" ".join(words[:n]), status="ocr"),
                dict(r, start=mid, text=" ".join(words[n:]), status="ocr"),
            ]
        self.fill(rows)
        self.snapshot = previous
        self.undo_button.setEnabled(True)

    def approve(self, all_rows):
        if all_rows and not self.m.ask(
            "Bạn đã kiểm tra cả những dòng có độ tin cậy thấp?"
        ):
            return
        for i in range(self.table.rowCount()) if all_rows else self.selected():
            self.table.item(i, 6).setText("Đã duyệt")
        self.color()

    def chat_txt(self):
        from .chat_txt import launch

        launch(self)

    def write_txt(self):
        from core.subtitle_manager import transcript_txt

        rows = self.rows()
        validate(rows, self.m.require()["duration"])
        p = QFileDialog.getSaveFileName(
            self, "Xuất TXT", str(available_file(Path(self.m.output.path.text()) / (film_from_window(self.m) + "_transcript.txt"))), "TXT (*.txt)"
        )[0]
        if p:
            if not p.lower().endswith(".txt"):
                p += ".txt"
            store.fresh(p)
            transcript_txt(p, rows)
            store.remember(p)
            self.m.status.setText(f"Đã xuất {len(rows)} dòng • {Path(p).name}")

    def load(self, txt=False):
        from .import310 import load
        return load(self)

    def import_rows(self, rows):
        from core.transcript_cleanup import symbol_noise

        kept = [r for r in rows if not symbol_noise(r["text"])]
        if not kept:
            raise ValueError("Không có lời thoại hợp lệ sau khi lọc ký hiệu.")
        self.m.show_rows(kept)
        if len(kept) != len(rows):
            self.snapshot = rows
            self.undo_button.setEnabled(True)
            self.receipt.setText(
                f"Đã lọc {len(rows) - len(kept)} dòng trên 60% ký hiệu lạ • Có thể hoàn tác"
            )

    def write(self):
        rows = self.rows()
        validate(rows, self.m.require()["duration"])
        p = QFileDialog.getSaveFileName(
            self, "Xuất SRT", str(available_file(Path(self.m.output.path.text()) / (film_from_window(self.m) + "_transcript.srt"))), "SRT (*.srt)"
        )[0]
        if p and p.lower().endswith(".srt"):
            store.fresh(p)
            srt(p, rows, sequential=True)
            store.remember(p)
            self.m.status.setText(f"Đã xuất {len(rows)} dòng • {Path(p).name}")
