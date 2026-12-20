from app.main_window import *


def test_window(clip, rows, work):
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.show()
    app.processEvents()
    assert w.tabs.count() == 13
    w.video = clip
    w.show_rows(rows)
    w.editor.table.item(0, 3).setText("Đã sửa")
    w.studio.key.setText("test_secret")
    path = work / "saved.json"
    save(path, w.editor.rows(), **w.project())
    raw = path.read_text("utf8")
    assert "test_secret" not in raw
    data = json.loads(raw)
    w.editor.fill([])
    w.load(clip["path"], data)
    until = time.monotonic() + 15
    while w.worker and time.monotonic() < until:
        app.processEvents()
        time.sleep(0.02)
    assert w.editor.rows()[0]["text"] == "Đã sửa"
    w.close()


def test_gui_pipeline(clip, work, monkeypatch):
    app = QApplication.instance() or QApplication([])
    w = Window()
    errors = []
    w.alert = errors.append
    w.info = errors.append
    w.ask = lambda s: False
    w.show()

    def wait():
        until = time.monotonic() + 90
        while w.worker and time.monotonic() < until:
            app.processEvents()
            time.sleep(0.02)
        assert not w.worker and not errors, errors

    w.load(clip["path"])
    wait()
    # A film restores its saved destination during load. Select a test-only folder afterward.
    w.output.path.setText(str(work/"ui"))
    w.importer.set_roi((0,0.75,1,1))
    w.ocr.go(False)
    wait()
    assert len(w.editor.rows()) == 2
    # Use the offline Piper model provided by the base installer.
    w.studio.backend.setCurrentText("Piper")
    w.generate(False)
    wait()
    w.export("mp4")
    wait()
    assert len(list(w.output.last.glob("*.mp4"))) == 1
    w.close()
