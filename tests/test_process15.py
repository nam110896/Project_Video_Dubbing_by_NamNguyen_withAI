import pytest, time, uuid, threading
from pathlib import Path
from app.main_window import Window, QApplication
from core.video_reader import Job, Cancelled, probe
from core.subtitle_processor import cue
from core.video_exporter import export
from core.media21 import render
from core import parts15
from tts import voice_manager as vm
from test_resume13 import sound


def wait(app, w, until=None):
    limit = time.monotonic() + 18
    until = until or (lambda: not w.worker)
    while not until() and time.monotonic() < limit:
        app.processEvents()
        time.sleep(0.005)
    assert until()


def open_film(app, clip, tmp_path):
    w = Window()
    w.ask = lambda *_: False
    w.errors = []
    w.alert = w.errors.append
    w.load(clip["path"])
    wait(app, w)
    assert not w.errors, w.errors
    w.output.path.setText(str(tmp_path))
    w.output.name.setText("Phim")
    w.ask = lambda *_: True
    return w


def test_two_voices(tmp_path, clip, monkeypatch):
    from app import workspace
    from tts import multi

    monkeypatch.setattr(workspace, "DATA", tmp_path)
    voices = multi.voices
    monkeypatch.setattr(
        multi, "voices", lambda kind: ["Adam"] if kind == multi.VIE else voices(kind)
    )
    app = QApplication.instance() or QApplication([])
    calls = []

    class Engine:
        def __init__(self, *a, **kw):
            pass

        def speak(self, text, opts, tmp):
            name = opts["voice"]
            calls.append((name, text))
            if sum(x[0] == name for x in calls) == 2:
                raise Cancelled()
            sound(tmp, 0.3)

    monkeypatch.setattr(vm, "Edge", Engine)
    monkeypatch.setattr(vm, "Nano", Engine)

    def choose(w, kind):
        w.studio.backend.setCurrentText(kind)
        w.studio.workers.setValue(1)

    w = open_film(app, clip, tmp_path)
    w.editor.fill(
        [
            dict(cue(i, i + 0.6, "Câu " + uuid.uuid4().hex, approved=True), id=i)
            for i in (1, 2, 3)
        ]
    )
    for kind in (multi.VIE, multi.EDGE):
        choose(w, kind)
        w.generate(False)
        assert w.resume_button.isHidden()
        wait(app, w)
        assert not w.resume_button.isHidden()
    assert w.queue.count() == 2
    assert "NamMinh" in w.queue.currentText()
    w.close()
    w = open_film(app, clip, tmp_path)
    choose(w, multi.VIE)
    assert "Adam" in w.queue.currentText()
    w.resume_button.click()
    wait(app, w)
    assert not w.errors, w.errors
    assert w.queue.count() == 1 and "NamMinh" in w.queue.currentText()
    assert len([n for n, t in calls if n == "Adam"]) == 4 and calls.count(calls[0]) == 1
    assert len([n for n, t in calls if "NamMinh" in n]) == 2
    w.discard_button.click()
    assert w.queue.count() == 0 and w.resume_button.isHidden()
    assert list(tmp_path.rglob("*.mp3"))
    w.close()


def test_ocr_restart(tmp_path, clip, monkeypatch):
    from app import workspace
    from app import subtitle_ocr_tab

    monkeypatch.setattr(workspace, "DATA", tmp_path)
    app = QApplication.instance() or QApplication([])
    seen = []

    def scan(*args, **kw):
        job = args[5]
        p = job.checkpoint / "progress.json"
        seen.append((job.checkpoint, args[6]))
        if len(seen) == 1:
            while True:
                job.check()
                time.sleep(0.01)
        assert p.exists()
        return [cue(0, 2, "Đã tiếp tục", approved=True)], []

    monkeypatch.setattr(subtitle_ocr_tab, "scan", scan)
    w = open_film(app, clip, tmp_path)
    w.importer.set_roi((0, 0.75, 1, 1), True)
    w.ocr.auto_review.setCurrentIndex(0)
    w.ocr.go(False)
    wait(app, w, lambda: bool(seen))
    w.stop.click()
    wait(app, w)
    w.close()
    w = open_film(app, clip, tmp_path)
    assert not w.resume_button.isHidden()
    w.resume_button.click()
    wait(app, w)
    assert seen[1] == (seen[0][0], True)
    assert not w.errors, w.errors
    assert w.editor.rows()[0]["text"] == "Đã tiếp tục"
    assert w.resume_button.isHidden()
    w.close()


@pytest.mark.parametrize("studio", [False, True])
def test_video_restart(tmp_path, clip, opt, monkeypatch, studio):
    monkeypatch.setattr(parts15, "SECONDS", 2)
    root = tmp_path / "work"
    root.mkdir()
    p = tmp_path / "line.wav"
    sound(p)
    rows = [dict(cue(1, 3, "Xin chào", approved=True), id=1)]
    cfg = dict(codec="libx264", resolution="Gốc", fps="Gốc", video=800, audio=128)

    def run(j):
        j.checkpoint = root
        if studio:
            return render(
                clip,
                rows,
                [p],
                dict(opt, loud=False, pause=0),
                cfg,
                tmp_path / "film.mp4",
                j,
            )[0]
        return export(clip, rows, [p], dict(opt, quality=23), tmp_path, "film", j)

    j = Job(lambda f, s: j.cancel() if "2/4" in s else None)
    with pytest.raises(Cancelled):
        run(j)
    part = next(root.glob("*.mp4"))
    t = part.stat().st_mtime_ns
    out = run(Job())
    assert part.stat().st_mtime_ns == t
    assert len(list(root.glob("*.mp4"))) == 4
    assert abs(probe(out, Job())["duration"] - 8) < 0.2


def test_translation_batches(tmp_path, monkeypatch):
    from core import translate as tr

    calls = []

    def fake(texts, lang, j):
        calls.append(texts)
        if len(calls) == 2:
            raise Cancelled()
        return ["Bản dịch"] * len(texts)

    monkeypatch.setattr(tr.nmt, "translate_texts", fake)
    rows = [cue(i, i + 1, "Hello " + str(i)) for i in range(32)]

    def run():
        j = Job()
        j.checkpoint = tmp_path
        return tr._translate(rows, "Anh", tr.nmt.NAME, "", j)

    with pytest.raises(Cancelled):
        run()
    assert len(run()) == 32 and len(calls) == 3


def test_cancel_only_active(tmp_path, clip, monkeypatch):
    from app import workspace

    monkeypatch.setattr(workspace, "DATA", tmp_path)
    app = QApplication.instance() or QApplication([])
    w = open_film(app, clip, tmp_path)

    def block(j):
        while True:
            j.check()
            time.sleep(0.01)

    w.run(block, lambda _: None, stage="auto")
    first = w.worker.record
    w.stop.click()
    wait(app, w)
    assert first.is_file()
    w.run(block, lambda _: None, stage="deep")
    second = w.worker.record
    w.discard_button.click()
    wait(app, w)
    assert first.is_file() and not second.exists()
    assert "Đã hủy" in w.status.text() and not w.errors
    w.close()


def test_close_during_work(tmp_path, clip, monkeypatch):
    from app import workspace

    monkeypatch.setattr(workspace, "DATA", tmp_path)
    app = QApplication.instance() or QApplication([])
    w = open_film(app, clip, tmp_path)

    def block(j):
        while True:
            j.check()
            time.sleep(0.01)

    w.run(block, lambda _: None, stage="auto")
    path = w.worker.record
    w.close()
    wait(app, w)
    assert path.exists()
    w = open_film(app, clip, tmp_path)
    assert w.queue.count() == 1 and "Auto" in w.queue.currentText()
    w.close()


def test_gpt_restart(monkeypatch, tmp_path):
    import json
    from core import gpt_review as g
    from test_gpt import response

    rows = [cue(i, i + 1, f"Dòng {i}") for i in range(40)]
    calls = []

    def fake(key, body):
        block = json.loads(body["input"][0]["content"][0]["text"])
        calls.append(block)
        if len(calls) == 2:
            raise Cancelled()
        return json.dumps(response(block))

    monkeypatch.setattr(g, "send", fake)

    def attempt():
        j = Job()
        j.checkpoint = tmp_path
        return g.online(rows, "", "SECRET", j)

    with pytest.raises(Cancelled):
        attempt()
    assert len(attempt()) == 40 and len(calls) == 3
    assert all("SECRET" not in f.read_text() for f in tmp_path.glob("*.json"))
