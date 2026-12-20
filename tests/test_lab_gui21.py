"""Exercise manual side-by-side selection and file dialogs without networking."""

from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QFileDialog
from app.main_window import Window
import csv


def test_lab_manual_exports(tmp_path):
    app = QApplication.instance() or QApplication([])
    app.setAttribute(Qt.AA_DontUseNativeDialogs, True)
    w = Window()
    w.show()
    tab = w.lab
    tab.model.setCurrentText("Ghi chú A")
    tab.extra.setText("Ghi chú B")
    tab.source.setPlainText("7\n00:00:00,000 --> 00:00:02,000\n[Vai C] Hello\n")
    tab.refresh(True)
    tab.table.item(0, 2).setText("Chào.")
    tab.table.item(0, 3).setText("Xin chào.")
    tab.table.setCurrentCell(0, 3)
    tab.choose()
    assert tab.best() == {7: "Xin chào."}
    for ext in ("srt", "csv"):
        p = tmp_path / ("dialog." + ext)

        def accept():
            d = app.activeModalWidget()
            assert isinstance(d, QFileDialog)
            from PySide6.QtWidgets import QLineEdit

            d.setDirectory(str(tmp_path))
            d.findChild(QLineEdit, "fileNameEdit").setText(p.name)
            d.accept()

        QTimer.singleShot(150, accept)
        tab.export(ext == "csv")
        if ext == "csv":
            with p.open(encoding="utf-8-sig") as f:
                records = list(csv.reader(f))
            assert len(records) == 3 and records[1][-1] == "Xin chào."
        else:
            assert p.read_text("utf8") == tab.raw().replace("Hello", "Xin chào.")
    w.close()
