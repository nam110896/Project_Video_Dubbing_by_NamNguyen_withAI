from PySide6.QtWidgets import QDialog
from .widgets import *
from core.subtitle_manager import stamp


class Review(QDialog):
    def __init__(self, parent, groups, cautious=False, viet_txt=False):
        super().__init__(parent)
        self.setWindowTitle("Duyệt phụ đề tiếng Việt • Ngoại tuyến")
        self.resize(980, 570)
        self.groups = groups
        self.viet_txt = viet_txt
        self.changed = {}
        detailed = any(b and b.get("why") for g, b in groups)
        box = QVBoxLayout(self)
        box.addWidget(
            label(
                "Kiểm tra trước khi tạo giọng. Bỏ dấu chọn để giữ nguyên đoạn gốc. Nhấp đúp vào đề xuất để sửa."
            )
        )
        if cautious:
            box.addWidget(
                label(
                    "Dòng Cần xem chưa được chọn. Hãy đối chiếu lời gốc trước khi chọn, nhất là số, tên và từ phủ định."
                )
            )
        t = self.table = QTableWidget(0, 4)
        t.setHorizontalHeaderLabels(["Áp dụng", "Bắt đầu", "Chữ ban đầu", "Đề xuất"])
        if detailed:
            t.setColumnCount(5)
            t.setHorizontalHeaderItem(4, QTableWidgetItem("Lý do cần xem"))
            t.setColumnWidth(4, 220)
            box.addWidget(
                label(
                    "Kiểm tra từng đề xuất. Nếu hai cột giống nhau, nhấp đúp để tự sửa. Bỏ chọn sẽ giữ nguyên."
                )
            )
        t.setColumnWidth(0, 110)
        t.setColumnWidth(1, 120)
        if viet_txt:
            t.setHorizontalHeaderLabels(
                ["Áp dụng", "Thời gian • Vai", "Chữ ban đầu", "Đề xuất"]
            )
            t.setColumnWidth(1, 230)
            box.addWidget(
                label(
                    "ID gốc ở cột trái. BO đã chọn sẵn. Áp dụng để bỏ phụ đề và giọng AI, giữ mốc các câu khác. Bỏ chọn để giữ dòng."
                )
            )
        else:
            t.verticalHeader().hide()
        for k in (2, 3):
            t.horizontalHeader().setSectionResizeMode(k, QHeaderView.Stretch)
        box.addWidget(t, 1)
        for i, (g, b) in enumerate(groups):
            if b is g[0]:
                continue
            n = t.rowCount()
            t.insertRow(n)
            self.changed[i] = n
            if detailed:
                reason = QTableWidgetItem(b.get("why", "") if b else "")
                reason.setFlags(reason.flags() & ~Qt.ItemIsEditable)
                t.setItem(n, 4, reason)
            if viet_txt:
                t.setVerticalHeaderItem(n, QTableWidgetItem(str(i + 1)))
            for k, v in enumerate(
                [
                    (
                        ("BO • Xóa" if viet_txt else "Bỏ nhiễu")
                        if b is None
                        else (
                            "Cần xem"
                            if b.get("uncertain")
                            else f"Gộp {len(g)} dòng" if len(g) > 1 else "Sửa chữ"
                        )
                    ),
                    (
                        (
                            stamp(g[0]["start"])
                            + " → "
                            + stamp(g[0]["end"])
                            + "\nVai "
                            + g[0]["speaker"]
                        )
                        if viet_txt
                        else stamp(g[0]["start"])
                    ),
                    "\n".join(r["text"] for r in g),
                    b["text"] if b else "",
                ]
            ):
                item = QTableWidgetItem(v)
                if k != 3 or b is None:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                if k == 0:
                    item.setCheckState(
                        Qt.Unchecked
                        if cautious and b and b.get("uncertain")
                        else Qt.Checked
                    )
                if k == 2:
                    item.setToolTip(v)
                t.setItem(n, k, item)
        t.resizeRowsToContents()
        self.summary = label("")
        box.addWidget(self.summary)
        row(
            box,
            *([] if detailed else [btn("Chọn hết", lambda: self.mark(True))]),
            btn("Bỏ chọn", lambda: self.mark(False)),
            btn("Hủy", self.reject),
            btn("Áp dụng lựa chọn", self.apply, True),
        )
        if any(b is None for _, b in groups):
            self.only_drop = QCheckBox("Xem dòng bỏ • DROP")
            self.only_drop.toggled.connect(self.filter_drop)
            row(
                box,
                self.only_drop,
                btn("Chọn các dòng bỏ", lambda: self.mark_drop(True)),
                btn("Giữ các dòng bỏ", lambda: self.mark_drop(False)),
            )
            box.addWidget(
                label(
                    "Bộ lọc chỉ thay đổi phần hiển thị. Áp dụng lựa chọn sẽ xử lý cả các dòng đã chọn đang ẩn."
                )
            )
        t.itemChanged.connect(self.count)
        self.count()

    def filter_drop(self, on):
        for i, n in self.changed.items():
            self.table.setRowHidden(n, on and self.groups[i][1] is not None)

    def mark_drop(self, yes):
        self.table.blockSignals(True)
        for i, n in self.changed.items():
            if self.groups[i][1] is None:
                self.table.item(n, 0).setCheckState(Qt.Checked if yes else Qt.Unchecked)
        self.table.blockSignals(False)
        self.count()

    def mark(self, yes):
        self.table.blockSignals(True)
        for n in self.changed.values():
            self.table.item(n, 0).setCheckState(Qt.Checked if yes else Qt.Unchecked)
        self.table.blockSignals(False)
        self.count()

    def count(self, *args):
        before = after = 0
        for i, (g, b) in enumerate(self.groups):
            before += len(g)
            after += int(b is not None) if self.checked(i) else len(g)
        removed = sum(
            self.checked(i) and b is None for i, (_, b) in enumerate(self.groups)
        )
        self.summary.setText(
            f"{before} dòng gốc   →   {after} dòng sau duyệt   •   Bỏ nhiễu {removed}   •   {len(self.changed)} đề xuất. Kiểm tra kỹ tên riêng và lời thoại ngắn."
        )

    def checked(self, i):
        return (
            i in self.changed
            and self.table.item(self.changed[i], 0).checkState() == Qt.Checked
        )

    def apply(self):
        out = []
        for i, (g, b) in enumerate(self.groups):
            if not self.checked(i):
                out.extend(g)
            elif b:
                t = self.table.item(self.changed[i], 3).text().strip()
                if not t:
                    QMessageBox.warning(
                        self, "Kiểm tra", "Đề xuất sửa không được để trống."
                    )
                    return
                if b.get("why") and len(g) == 1 and t == g[0]["text"]:
                    out.extend(g)
                    continue
                out.append(
                    dict(
                        b,
                        text=t,
                        status=(
                            "ocr"
                            if b.get("uncertain") and t == b["text"]
                            else "approved"
                        ),
                    )
                )
        if not out:
            QMessageBox.warning(self, "Kiểm tra", "Cần giữ ít nhất một dòng.")
            return
        if self.viet_txt:
            gaps = [
                (g[0]["start"], g[0]["end"])
                for i, (g, b) in enumerate(self.groups)
                if b is None and self.checked(i)
            ]
            if gaps:
                # Copy rows so Undo restores the original timing policy too.
                locked = []
                for r in out:
                    a, b = r["start"], r["end"]
                    mute = list(r.get("bo_mute", []))
                    mute.extend(
                        [max(a, x), min(b, y)] for x, y in gaps if x < b and y > a
                    )
                    locked.append(
                        dict(r, bo_locked=True, bo_mute=mute, anchor=[a, b], pace=1.0)
                    )
                out = locked
        self.result_rows = out
        self.accept()
