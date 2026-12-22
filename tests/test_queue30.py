import os, time, json
from pathlib import Path
import pytest
from core.queue30 import Store, ROOT, natural
from app.dashboard30 import Dashboard, QApplication


def test_store(tmp_path):
    s = Store(tmp_path)
    ids = [s.add(str(k), "ocr", str(k), {}) for k in range(100)]
    assert sorted(["EP10", "EP2"], key=natural) == ["EP2", "EP10"]
    s.move(ids[-1], 0)
    assert s.claim() == ids[-1] and s.claim() == None
    s.remove(ids[-1])
    assert len(s.all()) == 100
    s.recover()
    assert s.get(ids[-1])["status"] == "paused"
    assert s.claim() == ids[0]
    s.remove(ids[1])
    assert s.get(ids[1]) == None


def spin(app, test, timeout=90):
    start = time.monotonic()
    while not test():
        app.processEvents()
        time.sleep(0.015)
        assert time.monotonic() - start < timeout


@pytest.fixture
def ui():
    if not os.getenv("LOCALAPPDATA") or (
        ROOT.exists() and not (ROOT / ".queue-test").exists()
    ):
        pytest.skip("Run with empty temporary LOCALAPPDATA")
    app = QApplication.instance() or QApplication([])
    app.setQuitOnLastWindowClosed(False)
    d = Dashboard()
    (ROOT / ".queue-test").touch()
    for item in d.db.all():
        d.db.remove(item["id"])
    d.show()
    d.alert = print
    yield app, d
    if d.isVisible():
        d.close()


def test_pipeline(ui, clip, tmp_path):
    app, d = ui
    cfg = d.defaults()
    cfg["base"].update(ocr="Tesseract", threshold=0.4)
    cfg["folder"] = str(tmp_path)
    cfg["steps"].update(ai=False, polish=False, render=True)
    cfg["quick_mp4"] = True
    cfg["tts"]["backend"] = "Piper"
    from config.settings import VOICE

    cfg["tts"]["voices"] = dict.fromkeys("ABC", VOICE)
    i = d.add_video(clip["path"], "ocr", cfg)
    bad = d.db.add("missing", "ocr", tmp_path / "lost.mp4", {})
    e = d.open(12)
    e.book.source.setPlainText("Xin chào các bạn. Hẹn gặp lại.")
    e.book.name.setText("Sách mới")
    e.book.segment()
    e.submit(False)
    end = d.add_video(clip["path"], "auto", cfg)
    d.run_fifo()
    spin(app, lambda: not d.active and not d.current)
    for r in d.db.all():
        print(r["name"], r["status"], r["note"], r["output"], flush=True)
    assert d.db.get(i)["status"] == "done"
    assert d.db.get(bad)["status"] == "error"
    assert d.db.all()[2]["status"] == "done"
    assert Path(d.db.all()[2]["output"]).is_file()
    assert d.db.get(end)["status"] == "done" and Path(d.db.get(end)["output"]).is_file()


def test_pause(ui, clip, tmp_path):
    app, d = ui
    e = d.open(0)
    import shutil

    e.load(shutil.copyfile(clip["path"], tmp_path / "Pause.mp4"))
    spin(app, lambda: not e.worker)
    assert e.video
    e.ocr.engine.setCurrentText("Tesseract")
    e.ocr.conf.setValue(0.4)
    e.mode.setCurrentIndex(e.mode.findData("ocr"))
    e.submit(False)
    r = d.db.all()[0]
    d.run_fifo()
    spin(app, lambda: d.db.get(r["id"])["marker"] or not d.current)
    d.pause()
    spin(app, lambda: not d.current)
    print("pause", d.db.all()[0]["note"])
    assert d.db.get(r["id"])["status"] == "paused"
    d.resume()
    spin(app, lambda: not d.active and not d.current)
    assert d.db.get(r["id"])["status"] == "done"
    d.edit()
    e = d.editor
    spin(app, lambda: not e.worker)
    assert len(e.editor.rows()) == 2
    e.close()


def test_edit_other(ui, clip, tmp_path):
    app, d = ui
    cfg = d.defaults()
    cfg["base"].update(ocr="Tesseract", threshold=0.4)
    first = d.add_video(clip["path"], "ocr", cfg, "Phim A")
    second = d.add_video(clip["path"], "ocr", cfg, "Phim B")
    d.run_fifo()
    d.refresh(second)
    d.edit()
    e = d.editor
    spin(app, lambda: not e.worker)
    assert e.video
    for _ in range(12):
        app.processEvents()
        time.sleep(0.025)
    e.ocr.conf.setValue(0.71)
    e.submit(False)
    assert json.loads(d.db.get(first)["config"])["settings"]["base"]["threshold"] == 0.4
    assert (
        json.loads(d.db.get(second)["config"])["settings"]["base"]["threshold"] == 0.71
    )
    spin(app, lambda: not d.active and not d.current)
    assert all(r["status"] == "done" for r in d.db.all()), d.db.all()
    assert (ROOT / "Queue_report.txt").exists()


def test_book_restart(ui):
    from PySide6.QtCore import QSettings

    app, d = ui
    e = d.open(12)
    e.studio.backend.setCurrentText("Piper")
    e.book.source.setPlainText(
        "\n\n".join("Chào bạn hôm nay là ngày thứ " + str(i) + "." for i in range(1, 9))
    )
    e.book.name.setText("Sách thử")
    e.book.segment()
    e.submit(False)
    prefs = QSettings("VietDubPro", "Books27")
    prefs.setValue("last", "another_project")
    prefs.sync()
    i = d.db.all()[0]["id"]
    d.run_fifo()
    spin(app, lambda: d.db.get(i)["pct"] or not d.current)
    d.pause()
    spin(app, lambda: not d.current)
    assert d.db.get(i)["status"] == "paused"
    if d.isVisible():
        d.close()
    d2 = Dashboard()
    d2.show()
    assert not d2.current and d2.db.get(i)["status"] == "paused"
    d2.resume()
    spin(app, lambda: not d2.current and not d2.active)
    r = d2.db.get(i)
    assert r["status"] == "done", r["note"]
    assert Path(r["output"]).stat().st_size > 0
    prefs.sync()
    assert prefs.value("last") == "another_project"
    d2.close()


def test_controls(ui, tmp_path):
    app, d = ui
    ids = [
        d.db.add("Missing " + str(n), "ocr", tmp_path / str(n), {}) for n in range(3)
    ]
    d.refresh(ids[2])
    d.move_to(0)
    assert d.db.all()[0]["id"] == ids[2]
    d.ask = lambda *_: True
    d.cancel_job()
    assert d.db.get(ids[2])["status"] == "cancelled"
    d.run_fifo()
    d.stop_after()
    spin(app, lambda: not d.current)
    assert d.db.get(ids[0])["status"] == "error"
    assert d.db.get(ids[1])["status"] == "waiting"
    d.retry()
    d.signal("skip")
    spin(app, lambda: not d.active and not d.current)
    assert d.db.get(ids[0])["status"] == "paused"
    assert d.db.get(ids[1])["status"] == "error"
    d.refresh(ids[2])
    d.remove()
    assert not d.db.get(ids[2])
    d.db.change(ids[1], status="done")
    d.clear()
    assert [r["id"] for r in d.db.all()] == [ids[0]]
