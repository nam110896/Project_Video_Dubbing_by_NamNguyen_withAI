import pytest
import unicodedata
from app.main_window import QApplication, Window
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QPlainTextEdit, QPushButton
from PySide6.QtTest import QTest
from core import user_filters as rules
from core.subtitle_processor import cue


@pytest.fixture
def editor(tmp_path, monkeypatch):
    monkeypatch.setattr(rules, "DIRECTORY", tmp_path)
    app = QApplication.instance() or QApplication([])
    win = Window()
    win.ask = lambda s: True
    win.tabs.setCurrentIndex(2)
    win.show()
    e = win.editor
    e.jump = lambda *a: None
    e.fill(
        [
            cue(i, i + 1, t)
            for i, t in enumerate(
                ["L Ì", "Ngon quá. bit.ly/xx", "L Ì nhé", "Không!", "l ì", "BIT.LY/abc"]
            )
        ]
    )
    app.processEvents()
    yield e
    win.close()


def test_files(editor):
    exact, part = rules.paths()
    assert exact.name == "lọc_chính_xác.txt" and part.name == "lọc_tích_cực.txt"
    rules.save(exact, "\n " + unicodedata.normalize("NFD", "L Ì") + "  \n")
    editor.apply_rules(0)
    assert [r["start"] for r in editor.rows()] == [1, 2, 3, 4, 5]
    editor.apply_rules(1)
    assert [r["start"] for r in editor.rows()] == [2, 3, 4]
    editor.undo_review()
    assert len(editor.rows()) == 5
    editor.undo_review()
    assert len(editor.rows()) == 6
    rules.save(part, "L Ì")
    assert rules.matches(editor.rows(), 1) == [0, 2, 4]
    rules.save(part, "\n   \n")
    with pytest.raises(ValueError):
        rules.matches(editor.rows(), 1)
    assert rules.load(rules.paths()[1]) == "\n   \n"


def test_multi(editor):
    t = editor.table
    editor.multi.click()
    for i in [0, 2, 4]:
        QTest.mouseClick(
            t.viewport(), Qt.LeftButton, pos=t.visualItemRect(t.item(i, 3)).center()
        )
    assert editor.selected() == [0, 2, 4]
    editor.remove_btn.click()
    assert [r["start"] for r in editor.rows()] == [1, 3, 5]
    editor.undo_review()
    assert len(editor.rows()) == 6
    editor.find.setText("bit.ly")
    t.selectAll()
    assert editor.selected() == [1, 5]
    QTest.keyClick(t, Qt.Key_Delete)
    assert [r["start"] for r in editor.rows()] == [0, 2, 3, 4]
    assert not editor.remove_btn.isEnabled()


def test_add_selected(editor):
    editor.table.selectRow(3)

    def add():
        d = QApplication.activeModalWidget()
        buttons = {b.text(): b for b in d.findChildren(QPushButton)}
        buttons["Thêm dòng đang chọn"].click()
        buttons["Lưu"].click()

    QTimer.singleShot(0, add)
    editor.edit_rules()
    assert "Không!" in rules.load(rules.paths()[0]).splitlines()
    editor.apply_rules(0)
    assert [r["start"] for r in editor.rows()] == [1, 2, 4, 5]


def test_special(editor):
    part = rules.paths()[1]
    rules.save(part, ".*\n#\n[\n")
    assert rules.matches(
        [{"text": t} for t in ["Ok", "1#", ".*", "abc[", "a.b"]], 1
    ) == [1, 2, 3]
