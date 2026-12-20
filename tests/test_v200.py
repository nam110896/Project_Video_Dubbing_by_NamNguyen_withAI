import hashlib, time
import pytest
from core import ai_storage as s
from core.video_reader import Job
from app.main_window import Window, QApplication
from PySide6.QtWidgets import QDialog, QPushButton
from core.subtitle_processor import cue


@pytest.mark.parametrize("kind", [0, 1])
def test_offline_install(tmp_path, monkeypatch, kind):
    monkeypatch.setattr(
        s.requests, "get", lambda *a, **k: pytest.fail("Network accessed")
    )
    monkeypatch.setattr(s.q, "MODEL", tmp_path / "missing")
    monkeypatch.setattr(s, "DEFAULT", tmp_path / "missing")
    monkeypatch.setattr(s, "exe", None)
    with pytest.raises(ValueError, match="Tải AI"):
        s.install(tmp_path, kind, False, [], Job())
    assert not s.q.MODEL.exists()


def test_stage(tmp_path, monkeypatch):
    data = b"example"
    old = tmp_path / "old"
    monkeypatch.setattr(s.q, "MODEL", old)
    monkeypatch.setattr(s.q, "SIZE", len(data))
    monkeypatch.setattr(s.q, "SHA", hashlib.sha256(data).hexdigest())

    class R:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def raise_for_status(self):
            pass

        def iter_content(self, n):
            yield data

    monkeypatch.setattr(s.requests, "get", lambda *a, **k: R())
    p = s.download(tmp_path / "downloads", 0, False, Job())
    assert p.read_bytes() == data and s.q.MODEL == old
    monkeypatch.setattr(
        s.requests, "get", lambda *a, **k: pytest.fail("Network accessed")
    )
    model, _, _ = s.install(tmp_path / "app", 0, False, [p.parent], Job())
    assert model.read_bytes() == data and p.is_file()


def test_controls(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    w = Window()

    def dialog(d):
        assert d.windowTitle() in ("Tải AI", "Cài AI")
        found.append(d.windowTitle())
        return 0

    found = []
    monkeypatch.setattr(QDialog, "exec", dialog)
    w.download_ai.click()
    w.install_ai.click()
    assert found == ["Tải AI", "Cài AI"]
    for mode in range(3):
        w.mixer.mode.setCurrentIndex(mode)
        for key, spin in w.mixer.percent.items():
            assert spin.isEnabled() and w.mixer.levels[key].isEnabled()
            spin.setValue(46 + mode)
            assert w.mixer.cfg()[key] == (46 + mode) / 100
    w.show_rows([cue(0, 1, "Câu gốc")])
    job = Job()
    job.generated_files = w.generated_files
    temp = tmp_path / "new.wav"
    keep = tmp_path / "changed.wav"
    output = tmp_path / "final.mp4"
    for p in [temp, keep, output]:
        p.write_bytes(b"123")
    job.created(temp)
    job.created(keep)
    keep.write_bytes(b"12345")
    w.ask = lambda *_: False
    w.reset_process()
    assert temp.exists() and w.editor.rows()
    w.ask = lambda *_: True
    next(
        b
        for b in w.output.findChildren(QPushButton)
        if b.text() == "Hoàn tất và dọn dẹp"
    ).click()
    end = time.monotonic() + 5
    while w.worker and time.monotonic() < end:
        app.processEvents()
        time.sleep(0.01)
    assert not w.worker and not temp.exists() and output.exists() and keep.exists()
    assert not w.editor.rows() and w.tabs.currentIndex() == 0
    w.close()
