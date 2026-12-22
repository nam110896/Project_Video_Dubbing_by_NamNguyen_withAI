import time
from pathlib import Path
from app.main_window import QApplication, Window
from core.subtitle_processor import cue
from core import lab
from PySide6.QtTest import QTest


def wait(app, w):
    end = time.monotonic() + 30
    while w.worker and time.monotonic() < end:
        app.processEvents()
        time.sleep(0.01)
    assert not w.worker


def test_reopen21(clip):
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.show()
    w.load(clip["path"])
    wait(app, w)
    w.importer.set_roi((0.05, 0.6, 0.95, 0.99), True)
    w.player.view.masks = [(0.1, 0.2, 0.4, 0.3), (0.7, 0.4, 0.9, 0.8)]
    w.ocr.intro.setText("00:00:01")
    w.ocr.outro.setText("00:00:02")
    w.ocr.fps.setCurrentText("5")
    w.studio.key.setText("secret-not-saved-21")
    w.mixer.levels["voice"].setValue(195)
    w.editor.fill([dict(cue(2, 3, "Chào bạn."), id=18)])
    w.lab.source.setPlainText("18\n00:00:02,000 --> 00:00:03,000\n[Vai A] Hello\n")
    w.lab.refresh(True)
    w.lab.table.item(0, 2).setText("Chào bạn.")
    w.tabs.setCurrentIndex(6)
    QTest.qWait(950)
    home = w.workspace.home
    assert "Chào bạn." in (home / "Thử video_transcript.txt").read_text("utf8")
    assert "secret-not-saved-21" not in (home / "project.json").read_text("utf8")
    w.close()
    w = Window()
    w.show()
    w.workspace.resume()
    wait(app, w)
    assert w.workspace.home == home
    assert w.ocr.fps.currentText() == "5"
    assert w.ocr.read_span() == (1, 6)
    assert w.mixer.levels["voice"].value() == 195
    assert len(w.player.view.masks) == 2 and w.player.view.roi[1] == 0.6
    assert w.editor.rows()[0]["id"] == 18
    assert w.lab.best() == {18: "Chào bạn."}
    assert w.tabs.tabText(w.tabs.currentIndex()) == "AI Translation Lab"
    w.close()


def test_live_deep21(clip, tmp_path):
    import os, pytest

    if not os.getenv("LIVE_GGUF"):
        pytest.skip("Qwen absent")
    from core import builtin_qwen as q, deep
    from core.video_reader import Job

    q.EXE = Path(os.environ["LIVE_EXE"]).resolve()
    q.MODEL = Path(os.environ["LIVE_GGUF"]).resolve()
    try:
        path, rows, msg = deep.process(
            tmp_path, clip, (0, 0.75, 1, 1), "Tesseract", 2, 0.1, None, q.NAME, Job()
        )
        assert not msg
        docs = [
            lab.Document((path / (Path(clip["path"]).stem + "_" + name + ".txt")).read_text("utf8"))
            for name in ["cleaned_ocr", "transcript"]
        ]
        assert [[(r["id"], r["start"], r["end"]) for r in doc.rows] for doc in docs][
            0
        ] == [(r["id"], r["start"], r["end"]) for r in rows]
        print(path, rows)
    finally:
        q.release()


def test_interrupted21(clip, tmp_path):
    from core.video_reader import Job
    import json

    app = QApplication.instance() or QApplication([])
    w = Window()
    w.show()
    w.load(clip["path"])
    wait(app, w)
    w.editor.fill([dict(cue(1, 2, "Lưu khi dừng."), id=99)])
    dest = w.workspace.home / "Thử video_transcript.txt"
    w.run(
        lambda j: j.run(["-re", "-i", clip["path"], "-f", "null", "-"]), lambda _: None
    )
    QTest.qWait(180)
    w.close()
    wait(app, w)
    assert not w.isVisible()
    assert dest.read_text("utf8").startswith("99\n")


def test_profile21(tmp_path):
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.workspace.profile.setCurrentText(tmp_path.name)
    w.mixer.levels["music"].setValue(79)
    w.workspace.store()
    w.mixer.levels["music"].setValue(50)
    w.workspace.load_profile()
    assert w.mixer.levels["music"].value() == 79
    w.close()


import pytest

@pytest.mark.parametrize("button", ["PROCESS TO MP4", "Tạo thẳng MP4"])
def test_gui_mp421(clip, tmp_path, button):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMessageBox, QPushButton

    app = QApplication.instance() or QApplication([])
    w = Window()
    w.show()
    w.load(clip["path"])
    wait(app, w)
    w.output.path.setText(str(tmp_path))
    w.output.name.setText("xuất")
    w.studio.backend.setCurrentText("Piper")
    w.editor.fill([dict(cue(1, 4, "Xin chào."), id=12)])
    w.tabs.setCurrentIndex(2)

    if button == "Tạo thẳng MP4":
        w.options.checks["mp4"].setChecked(False)
        w.options.checks["mix"].setChecked(False)

    def dismiss():
        for obj in app.topLevelWidgets():
            if isinstance(obj, QMessageBox) and obj.isVisible():
                obj.reject()

    timer = QTimer()
    timer.timeout.connect(dismiss)
    timer.start(60)
    next(
        b for b in w.editor.findChildren(QPushButton) if b.text() == button
    ).click()
    wait(app, w)
    timer.stop()
    assert (tmp_path / "xuất" / "xuất_VI.mp4").is_file() and (tmp_path / "xuất" / "xuất_transcript.txt").is_file()
    from core.video_reader import probe, Job
    result = probe(tmp_path / "xuất" / "xuất_VI.mp4", Job())
    assert result["codec"] == "h264" and result["audio"] == "aac"
    report = (tmp_path/"xuất"/"xuất_thong_tin.txt").read_text("utf-8-sig")
    assert "Piper" in report and "FPS" in report and "thời gian" in report.lower()
    assert Path(w.output.tracks.currentData()).is_file()
    if button == "PROCESS TO MP4":
        assert w.peak.value() > 0
    else:
        assert not w.options.checks["mp4"].isChecked()
    w.close()
