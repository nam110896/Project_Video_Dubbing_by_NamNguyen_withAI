import pytest
from core import lab, google_modes as gm
from core.video_reader import Job, Cancelled
from app.main_window import QApplication, Window
from PySide6.QtWidgets import QLineEdit

cfg = dict(language="Anh", batch=16, context=8192, prompt="")
source = "7\r\n00:00:01,000 --> 00:00:02,000\r\n[Vai B] Hello\r\n"


def test_parse():
    assert (
        gm.parse_web('<div class="result-container">Xin <b>chào</b> &amp; cảm ơn</div>')
        == "Xin chào & cảm ơn"
    )
    for page in (
        "captcha",
        "<div class='t0'>X",
        '<div class="t0"></div>',
        '<div class="t0">Hi</div>' * 2,
    ):
        with pytest.raises(ValueError):
            gm.parse_web(page)


def test_limits():
    rows = [{"text": "a" * 100}] * 12005
    blocks = list(gm.groups(rows, list(range(len(rows))), 100))
    assert max(map(len, blocks)) == 45
    assert sum(blocks, []) == list(range(len(rows)))


def test_safety(tmp_path):
    doc = lab.Document(source)
    with pytest.raises(ValueError, match="khóa"):
        lab.run(tmp_path, doc, gm.CLOUD, cfg, Job())
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        lab.run(tmp_path, doc, gm.FREE, cfg, j)
    for mode in gm.MODES:
        name = lab.result_key(mode, cfg)
        lab.write(tmp_path, doc.key, name, {7: ("Xin chào", 5)})
        assert lab.run(tmp_path, doc, mode, dict(cfg, batch=2), Job()) == 0
        assert lab.fetch(tmp_path, doc.key, name)[7] == ("Xin chào", 5)


def test_compare(tmp_path):
    app = QApplication.instance() or QApplication([])
    w = Window()
    tab = w.lab
    tab.source.setPlainText(source)
    tab.google_key.setText("not-a-real-key")
    assert tab.google_key.echoMode() == QLineEdit.Password
    assert "not-a-real-key" not in str(w.workspace.snapshot())
    tab.extra.setText(gm.CLOUD)
    tab.model.setCurrentText(gm.FREE)
    tab.refresh(True)
    tab.home = tmp_path
    assert tab.models == list(gm.MODES)
    tab.table.item(0, 2).setText("Chào")
    tab.table.item(0, 3).setText("Xin chào")
    tab.table.setCurrentCell(0, 3)
    tab.choose()
    assert lab.fetch(tmp_path, tab.doc.key, "@best")[7][0] == "Xin chào"
    assert tab.doc.render({7: "Xin chào"}).replace("\r", "") == source.replace(
        "Hello", "Xin chào"
    ).replace("\r", "")
    w.close()


def test_sample_decline():
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMessageBox

    app = QApplication.instance() or QApplication([])
    w = Window()
    tab = w.lab
    tab.source.setPlainText("\n".join("Hello " + str(i) for i in range(15)))
    tab.google_key.setText("example")
    prompts = []

    def decline():
        dialog = app.activeModalWidget()
        if isinstance(dialog, QMessageBox):
            prompts.append(dialog.text())
            dialog.button(QMessageBox.No).click()

    QTimer.singleShot(100, decline)
    tab.google_mode("sample")
    assert len(prompts) == 1 and prompts[0].count("10 câu") == 1
    assert w.worker is None
    assert tab.models == list(gm.MODES)
    w.close()
