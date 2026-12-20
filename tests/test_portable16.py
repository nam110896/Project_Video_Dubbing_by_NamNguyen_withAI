import shutil, json, uuid, os
from pathlib import Path
import pytest
from app import workspace, project16, process15
from app.main_window import Window, QApplication, Worker
from core import portable16 as pack, subtitle_detector as detector
from core.video_reader import Job, Cancelled
from core.subtitle_processor import cue
from tts import voice_manager as vm
from test_resume13 import sound
from test_process15 import wait


@pytest.fixture
def rig(monkeypatch, tmp_path, clip):
    app = QApplication.instance() or QApplication([])
    src = tmp_path / "Phim A.mp4"
    shutil.copy2(clip["path"], src)
    ws = []

    def start(src, local):
        monkeypatch.setattr(workspace, "DATA", tmp_path / local)
        w = Window()
        ws.append(w)
        w.ask = lambda *_: False
        w.info = lambda *_: None
        w.errors = []
        w.alert = w.errors.append
        w.load(str(src))
        wait(app, w)
        assert not w.errors, w.errors
        return w

    w = start(src, "A")
    w.output.path.setText(str(tmp_path / "old"))
    w.output.name.setText("Phim A")
    w.importer.set_roi((0, 0.75, 1, 1), True)
    w.ocr.engine.setCurrentText("PaddleOCR")
    w.ocr.fps.setCurrentText("5")
    w.ocr.auto_review.setCurrentIndex(0)
    w.ocr.conf.setValue(0.8)
    w.studio.backend.setCurrentText("Piper")
    w.studio.workers.setValue(1)
    for k in ("first", "second", "ai", "polish"):
        w.options.checks[k].setChecked(False)
    w.options.checks["render"].setChecked(True)
    yield app, w, src, start
    for w in ws:
        if not w.workspace.busy:
            w.close()


def move(app, w, src, start, root):
    w.close()
    target = root.parent / "B-drive" / "Tên đổi ở B"
    shutil.copytree(root, target, copy_function=shutil.copyfile)
    root.rename(root.with_name("offline-A"))
    src.unlink()
    w = start(target, "B")
    assert w.workspace.home == target / "State" and w.output.path.text() == str(
        target / "Output"
    )
    assert Path(w.video["path"]).is_relative_to(target)
    assert not w.resume_button.isHidden()
    return w, target


@pytest.mark.parametrize("auto", [False, True])
def test_move_ocr(rig, tmp_path, monkeypatch, auto):
    app, w, source, start = rig
    root = tmp_path / "project-phimA"
    if auto:
        project16.create(w, root)
        wait(app, w)
        assert not w.errors, w.errors
    initial = w.video["key"]
    orig = Worker.update

    def pause(self, f, msg):
        orig(self, f, msg)
        if "OCR •" in msg and f >= (0.20 if auto else 0.40):
            self.job.cancel()

    monkeypatch.setattr(Worker, "update", pause)
    if auto:
        w.auto_process()
    else:
        w.ocr.go(False)
    wait(app, w)
    assert not w.errors, w.errors
    cp = next(w.workspace.home.glob("work_*/ocr-*.json"))
    n = json.loads(cp.read_text())["next_sample"]
    assert n >= 16 and n < 40
    monkeypatch.setattr(Worker, "update", orig)
    if not auto:
        project16.create(w, root)
        wait(app, w)
        assert not w.errors, w.errors
    w, target = move(app, w, source, start, root)
    assert w.video["key"] == initial
    starts = []
    stream = detector.stream

    def watch(*a, **kw):
        starts.append(a[3])
        return stream(*a, **kw)

    monkeypatch.setattr(detector, "stream", watch)
    w.resume_button.click()
    wait(app, w)
    assert not w.errors, w.errors
    assert starts and starts[0] == pytest.approx((n - 1) / 5)
    assert w.editor.rows()
    assert w.resume_button.isHidden()
    if auto:
        assert list((target / "Output").rglob("*_VI.mp4"))
        assert list((target / "Voices").glob("*.wav"))


def test_move_voice(rig, tmp_path, monkeypatch):
    from core import performance18 as perf
    monkeypatch.setattr(perf,"FILE",tmp_path/"device_a")
    perf.save("Custom",1)
    app, w, source, start = rig
    root = tmp_path / "project-voice"
    calls = []

    class Engine:
        def speak(self, text, opts, p):
            calls.append(text)
            if len(calls) == 2:
                raise Cancelled()
            sound(p, 0.3)

    monkeypatch.setattr(vm, "Local", Engine)
    w.editor.fill(
        [
            dict(cue(i, i + 0.9, "Chào " + uuid.uuid4().hex, approved=True), id=i)
            for i in range(1, 4)
        ]
    )
    w.studio.key.setText("PRIVATE_KEY")
    w.generate(False)
    wait(app, w)
    assert len(calls) == 2
    project16.create(w, root)
    wait(app, w)
    assert not w.errors, w.errors
    assert len(list((root / "Voices").glob("*.wav"))) == 1
    monkeypatch.setattr(perf,"FILE",tmp_path/"device_b")
    perf.save("Custom",2)
    for file in (root / "State").glob("*.json"):
        txt = file.read_text()
        assert "PRIVATE_KEY" not in txt and str(source) not in txt
    w, target = move(app, w, source, start, root)
    w.ask = lambda *_: True
    w.resume_button.click()
    wait(app, w)
    assert not w.errors, w.errors
    assert len(calls) == 4 and calls.count(calls[0]) == 1
    assert len(list((target / "Voices").glob("*.wav"))) == 3
    assert list((target / "Output").rglob("*.mp3"))


def test_damage_and_cancel(rig, tmp_path):
    app, w, src, start = rig
    root = tmp_path / "project-verify"
    j = Job()
    j.cancel()
    assert w.workspace.flush(True)
    with pytest.raises(Cancelled):
        pack.create(
            root,
            w.video,
            w.workspace.home,
            w.workspace.voice_dir(),
            w.output.path.text(),
            None,
            j,
        )
    assert not root.exists() and src.exists()
    project16.create(w, root)
    wait(app, w)
    assert not w.errors, w.errors
    p = next((root / "Media").glob("*.mp4"))
    w.close()
    b = p.read_bytes()
    p.write_bytes(b[:-1] + bytes([b[-1] ^ 1]))
    with pytest.raises(ValueError, match="thay đổi"):
        pack.validate(root, Job())
    with pytest.raises(ValueError):
        pack.inside(root, "Media/../../file")


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    # Exercise the real frame reader, scheduler, MP3, MP4 and UI without loading model runtimes.
    class Engine:
        def __init__(self, *_):
            pass

        def read(self, *a):
            return ("Xin chào Việt Nam.", 0.99, 0)

    class Voice:
        def speak(self, text, opts, p):
            sound(p, 0.6)

    monkeypatch.setattr(detector, "OCR", Engine)
    monkeypatch.setattr(vm, "Local", Voice)


def test_move_encoded_parts(rig, tmp_path, monkeypatch):
    from core import parts15

    app, w, src, start = rig
    root = tmp_path / "project-exports"
    project16.create(w, root)
    wait(app, w)
    assert not w.errors, w.errors
    w.editor.fill([dict(cue(1, 3, "Xin chào.", approved=True), id=1)])
    w.output.quality.setCurrentIndex(2)
    monkeypatch.setattr(parts15, "SECONDS", 2)
    initial = Worker.update

    def pause(self, f, msg):
        initial(self, f, msg)
        if "đoạn hình" in msg and "2/4" in msg:
            self.job.cancel()

    monkeypatch.setattr(Worker, "update", pause)
    w.generate(False, direct_mp4=True)
    wait(app, w)
    assert not w.errors, w.errors
    part = next((root / "State").glob("work_*/*.mp4"))
    assert part.is_file()
    assert len(list((root / "Output").rglob("*.mp3"))) == 1
    monkeypatch.setattr(Worker, "update", initial)
    w, target = move(app, w, src, start, root)
    log = []

    def record(self, f, msg):
        log.append(msg)
        initial(self, f, msg)

    monkeypatch.setattr(Worker, "update", record)
    w.ask = lambda msg: "Tiếp tục" in msg
    w.resume_button.click()
    wait(app, w)
    assert not w.errors, w.errors
    assert any("Dùng lại đoạn hình" in msg for msg in log), log[-15:]
    assert len(list((target / "Output").rglob("*.mp3"))) == 1
    assert len(list((target / "Output").rglob("*.mp4"))) == 1


def test_refuse_overwrite(rig, tmp_path):
    app, w, src, start = rig
    root = tmp_path / "existing"
    root.mkdir()
    (root / "keep").write_text("ok")
    with pytest.raises(ValueError):
        pack.create(
            root,
            w.video,
            w.workspace.home,
            w.workspace.voice_dir(),
            w.output.path.text(),
            None,
            Job(),
        )
    assert (root / "keep").read_text() == "ok"


def test_folder_stores_settings_and_srt(rig, tmp_path):
    app, w, src, start = rig
    root = tmp_path / "project-finished"
    project16.create(w, root)
    wait(app, w)
    assert not w.errors, w.errors
    w.ocr.go(False)
    wait(app, w)
    assert not w.errors, w.errors
    assert list((root / "State" / "Scans").glob("*.srt"))
    original = w.editor.rows()
    w.close()
    new = tmp_path / "moved"
    root.rename(new)
    w = start(new, "B")
    assert w.editor.rows() == original
    assert w.workspace.voice_dir() == new / "Voices"
    assert w.ocr.fps.currentText() == "5"
    assert w.resume_button.isHidden()
