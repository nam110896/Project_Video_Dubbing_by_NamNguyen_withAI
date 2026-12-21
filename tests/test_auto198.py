from app.main_window import Window, QApplication
from core import local_review as ai, builtin_qwen as q
from core.subtitle_processor import cue
from core.video_reader import Job, probe
from core.audio_mixer import envelope
import soundfile as sf
import time


def test_levels(tmp_path):
    p = tmp_path / "levels.wav"
    envelope(
        [cue(2, 4, "Xin chào"), cue(3, 5, "Em")],
        1,
        6,
        dict(music=0.8, dialog=0.2),
        p,
        Job(),
    )
    data, sr = sf.read(p)
    assert abs(data[0, 0] - 0.8) < 0.001
    assert abs(data[3 * sr, 0] - 0.2) < 0.001
    assert abs(data[5 * sr, 0] - 0.8) < 0.001


def test_automatic(tmp_path, clip, monkeypatch):
    app = QApplication.instance() or QApplication([])
    w = Window()
    errors = []
    w.alert = errors.append
    w.ask = lambda text: text.startswith("Quét lại video")
    w.output.name.setText("Phim")
    w.importer.set_roi((0,.75,1,1),True)
    w.ocr.intro.setText("00:00:000")
    w.ocr.outro.setText("00:00:000")
    w.studio.backend.setCurrentText("Piper")
    w.deep_model.setCurrentText(q.NAME)
    for key in ("ai","render"):w.options.checks[key].setChecked(True)
    w.options.checks["polish"].setChecked(False)
    w.video = clip
    w.output.path.setText(str(tmp_path))
    w.mixer.mode.setCurrentIndex(0)
    assert all(x.isEnabled() for x in w.mixer.levels.values())
    w.mixer.levels["dialog"].setValue(15)
    assert w.mixer.mode.currentIndex() == 1
    w.show_rows([cue(1, 5, "Lỗi", 0.2)])
    w.editor.table.item(0, 3).setText("Xin chào")
    monkeypatch.setattr(q, "ready", lambda: True)

    def review(rows, names, model, j):
        assert rows[0]["text"] == "Xin chào"
        return [([rows[0]], dict(rows[0], text="Xin chào bạn"))]

    monkeypatch.setattr(ai, "review", review)
    from core import subtitle_detector
    current=w.editor.rows()
    monkeypatch.setattr(subtitle_detector,"scan",lambda *a,**kw:current)
    w.auto_process()
    limit = time.monotonic() + 45
    while w.worker and time.monotonic() < limit:
        app.processEvents()
        time.sleep(0.01)
    assert not errors and not w.worker
    assert len(list(tmp_path.iterdir())) == 1
    assert probe(next(tmp_path.glob("*/*_VI.mp4")), Job())["audio"] == "aac"
    assert w.editor.rows()[0]["text"] == "Xin chào bạn"
    w.ask = lambda text: True
    w.editor.undo_review()
    assert w.editor.rows()[0]["text"] == "Xin chào"
    w.close()
