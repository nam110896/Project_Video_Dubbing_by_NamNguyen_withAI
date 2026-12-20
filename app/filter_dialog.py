from PySide6.QtWidgets import QDialog
from .widgets import *
from core import user_filters as rules


def edit(editor):
    files = rules.paths()
    texts = [rules.load(p) for p in files]
    d = QDialog(editor)
    d.setWindowTitle("Sửa tệp lọc • Mỗi dòng một chuỗi")
    d.resize(600, 430)
    box = QVBoxLayout(d)
    box.addWidget(
        label(
            "Dòng trống được bỏ qua. Các ký tự như #, . và * được hiểu theo nghĩa đen."
        )
    )
    tabs = QTabWidget()
    box.addWidget(tabs)
    fields = []
    for i, p in enumerate(files):
        page = QWidget()
        area = QVBoxLayout(page)
        area.addWidget(
            label(
                "Xóa cả dòng nếu chứa một chuỗi bất kỳ trong danh sách. Không phân biệt hoa thường. Tránh nhập chuỗi quá ngắn."
                if i
                else "Chỉ xóa khi toàn bộ lời thoại trùng một dòng trong tệp, kể cả chữ hoa, chữ thường và dấu câu."
            )
        )
        field = QPlainTextEdit()
        field.setPlainText(texts[i])
        field.setLineWrapMode(QPlainTextEdit.NoWrap)
        fields.append(field)
        area.addWidget(field)
        tabs.addTab(page, p.name)

    def add():
        f = fields[tabs.currentIndex()]
        seen = set(f.toPlainText().splitlines())
        for i in editor.selected():
            t = editor.table.item(i, 3).text().strip()
            if t and t not in seen:
                f.appendPlainText(t)
                seen.add(t)

    def store():
        try:
            for f, path, old in zip(fields, files, texts):
                if f.document().isModified() and rules.load(path) != old:
                    raise ValueError(
                        "Tệp đã được sửa bên ngoài. Hãy sao chép phần cần giữ rồi mở lại tệp."
                    )
            for f, path in zip(fields, files):
                if f.document().isModified():
                    rules.save(path, f.toPlainText())
                    f.document().setModified(False)
        except ValueError as exc:
            editor.m.alert(exc)
            return
        d.accept()

    insert = btn("Thêm dòng đang chọn", add)
    insert.setEnabled(bool(editor.selected()))
    row(
        box,
        insert,
        btn("Mở thư mục", lambda: folder(rules.DIRECTORY)),
        btn("Hủy", d.reject),
        btn("Lưu", store, True),
    )
    if d.exec():
        editor.receipt.setText(
            "Đã lưu danh sách. Nhấn nút lọc tương ứng để xóa các dòng khớp."
        )
    d.deleteLater()
