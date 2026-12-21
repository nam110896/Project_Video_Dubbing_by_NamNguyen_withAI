import time, uuid
import numpy as np
import soundfile as sf
import pytest
from core.video_reader import Job, Cancelled, probe
from core.subtitle_processor import cue
from core.media21 import render
from core.auto_timing import align
from core.audio_sync import timeline
from tts.tts_cache import plan
from tts import voice_manager as vm


def sound(p, d=1):
    sf.write(p, np.sin(np.arange(int(d * 24000)) * 0.09) * 0.1, 24000)


def test_long_render(clip, opt, tmp_path):
    p = tmp_path / "long.wav"
    sound(p, 14)
    j = Job()
    cfg = dict(codec="libx264", resolution="Gốc", fps="Gốc", video=900, audio=128)
    rows = [dict(cue(0, 0.1, "Xin chào"), id=1), dict(cue(0.1, 0.3, "Chào"), id=2)]
    options = dict(opt, pause=0.5, high=1.35, rate=1.2, loud=False, extend=False)
    fitted, clips = align(rows, [p, p], 8, options, j)
    assert all(r["pace"] == 1.35 for r in fitted)
    assert fitted[0]["end"] > fitted[1]["start"]
    out, _ = render(clip, rows, [p, p], options, cfg, tmp_path / "long.mp4", j)
    assert abs(probe(out, j)["duration"] - fitted[-1]["end"]) < 0.25
    assert fitted[-1]["end"] >= fitted[1]["start"] + sf.info(clips[1]).duration


def test_bo(tmp_path):
    p = tmp_path / "locked.wav"
    sound(p, 4)
    r = dict(cue(0.2, 0.6, "Dài"), bo_locked=True, bo_mute=[[0.3, 0.4]])
    rows, clips = align([r], [p], 1, {}, Job())
    assert rows[0]["start"] == 0.2 and rows[0]["pace"] == 1.35
    assert align(rows, [p], 1, {}, Job())[0] == rows
    out = tmp_path / "out.wav"
    timeline(rows, clips, rows[0]["end"], out, Job())
    audio, _ = sf.read(out)
    source, _ = sf.read(clips[0])
    assert not audio[7200:9600].any()
    assert np.allclose(audio[9600 : 9600 + len(source) - 2400], source[2400:])


@pytest.mark.parametrize("stop", [False, True])
def test_reopen(clip, tmp_path, monkeypatch, stop):
    from core import performance18
    monkeypatch.setattr(performance18,"load",lambda:("Custom",1))
    from app import workspace
    monkeypatch.setattr(workspace,"DATA",tmp_path/"state")
    from app.main_window import Window, QApplication
    from PySide6.QtWidgets import QPushButton
    from core.local229 import inventory

    app = QApplication.instance() or QApplication([])
    errors = []

    def wait(w):
        end = time.monotonic() + 20
        while w.worker and time.monotonic() < end:
            app.processEvents()
            time.sleep(0.01)
        assert not w.worker

    def open_project():
        w = Window()
        w.ask = lambda *_: False
        w.alert = errors.append
        w.load(clip["path"])
        wait(w)
        return w

    w = open_project()
    w.output.path.setText(str(tmp_path))
    w.output.name.setText("Resume")
    w.studio.backend.setCurrentText("Piper")
    w.studio.workers.setValue(1)
    rows = [
        dict(cue(i, i + 0.1, "Chào " + uuid.uuid4().hex, approved=True), id=i)
        for i in (1, 2, 3)
    ]
    w.editor.fill(rows)
    calls = []

    class Fake:
        def speak(self, text, opts, tmp):
            calls.append(text)
            if len(calls) == 2:
                if stop:
                    raise Cancelled()
                raise ValueError("Simulated")
            sound(tmp)

    monkeypatch.setattr(vm, "Local", Fake)
    w.generate(False)
    wait(w)
    assert bool(errors) == (not stop)
    assert len(calls) == 2
    pending = w.workspace.home / "voice_pending.json"
    assert pending.is_file()
    assert not inventory(session=w.generated_files)
    errors.clear()
    w.close()
    w = open_project()
    messages = []
    w.ask = lambda msg: messages.append(msg) or True
    next(
        b for b in w.findChildren(QPushButton) if b.text() == "Tiếp tục tạo giọng"
    ).click()
    wait(w)
    assert not errors, errors
    assert any("1/3" in x for x in messages)
    assert len(calls) == 4 and calls[1] == calls[2] and calls.count(calls[0]) == 1
    assert not pending.exists()
    assert list(tmp_path.rglob("*.mp3"))
    w.close()


def test_large_resume(config, tmp_path):
    rows = [cue(i, i + 0.5, "Câu " + str(i)) for i in range(11945)]
    tasks, q = plan(rows, config, tmp_path)
    sound(tasks[-1][0], 0.1)
    tasks[0][0].write_bytes(b"broken")
    _, q = plan(rows, config, tmp_path, job=Job())
    assert q["ready"] == 1 and q["requests"] == 11944


@pytest.mark.parametrize("workers", [1, 2])
def test_actual_stop(tmp_path, config, workers, monkeypatch):
    j = Job()

    def speak(self, text, opts, p):
        sound(p, 0.1)
        j.cancel()

    monkeypatch.setattr(vm, "Local", type("TestLocal", (), dict(speak=speak)))
    rows = [cue(i, i + 0.25, "Chào " + str(i)) for i in range(5)]
    cfg = dict(config, workers=workers)
    tasks, q = plan(rows, cfg, tmp_path)
    with pytest.raises(Cancelled):
        vm.generate(tasks, {}, j, dict(cached=0, generated=0, failed=0), q["chars"])
    assert 1 <= plan(rows, cfg, tmp_path)[1]["ready"] <= workers
    p = next(tmp_path.glob("*.wav"))
    p.write_bytes(p.read_bytes()[:-480])
    from tts.tts_cache import valid

    assert not valid(p)
