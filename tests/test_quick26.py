"""Quick MP4 original gain, profile persistence, and safe cache reuse."""
import numpy as np
import pytest
import soundfile as sf
from core import quick24
from core.subtitle_processor import cue
from core.video_exporter import export
from core.video_reader import Job, probe
from core.media21 import render
from test_fast22 import tone, stream


@pytest.mark.parametrize("pct", [0, 30, 50, 100])
@pytest.mark.parametrize("automatic", [False, True])
def test_quick_gain(tmp_path, opt, pct, automatic):
    j = Job()
    j.project_root = tmp_path / "project"
    movie = tmp_path / "source.mp4"
    j.run(["-f", "lavfi", "-i", "color=s=160x120:r=25:d=2",
           "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
           "-c:v", "libx264", "-c:a", "aac", "-ac", 2, movie])
    v = probe(movie, j)
    speech = tmp_path / "speech.wav"
    sf.write(speech, 0.1 * np.sin(2*np.pi*880*np.arange(36000)/24000), 24000)
    rows = [dict(cue(0, 1.5, "Xin chào"), id=1)]
    settings = dict(opt, quick_mp4=True, quick_original_pct=pct, mode=2,
                    voice=.25, original=.8, dialog=.1, music=.9,
                    normalize=True, quality=23, rate=1, extend=False,
                    overlap=True, reach=1, fast_export=not automatic)
    saved = settings.copy()
    if automatic:
        out, peak = render(v, rows, [speech], settings, {}, tmp_path/"output.mp4", j)
        assert peak is None
    else:
        # Test the manual selected-track route, rather than the TTS timeline.
        settings["track"] = str(speech)
        saved["track"] = str(speech)
        out = export(v, rows, [], settings, tmp_path, "output", j)
    assert settings == saved
    assert stream(out) == stream(movie)
    assert tone(out, 440) / tone(movie, 440) == pytest.approx(pct/100, abs=.035)
    assert tone(out, 880) / tone(speech, 880) == pytest.approx(1, abs=.05)


def test_cache_gain_isolation(tmp_path, monkeypatch, opt):
    monkeypatch.setattr(quick24, "SECONDS", 2)
    job = Job()
    job.project_root = tmp_path / "project"
    movie = tmp_path / "source.mp4"
    job.run(["-f", "lavfi", "-i", "color=s=160x120:r=25:d=4",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=4",
             "-c:v", "libx264", "-c:a", "aac", movie])
    speech = tmp_path / "speech.wav"
    sf.write(speech, .1*np.sin(2*np.pi*880*np.arange(96000)/24000), 24000)
    v = probe(movie, job)
    rows = [dict(cue(0, 1.5, "Xin chào"), id=1)]
    settings = dict(opt, track=str(speech), quick_mp4=True, fast_export=True)
    for p, hits in ((None, 0), (50, 2), (30, 0), (0, 0), (30, 2), (50, 2)):
        if p is None:
            settings.pop("quick_original_pct", None)
        else:
            settings["quick_original_pct"] = p
        out = export(v, rows, [], settings, tmp_path, "cache_test", job)
        assert job.mix_hits == hits
        assert tone(out, 440) / tone(movie, 440) == pytest.approx((50 if p is None else p)/100, abs=.035)


def test_gain_settings_and_pending(tmp_path, clip, monkeypatch):
    from app import workspace, process15
    from app.main_window import QApplication, Window
    from test_process15 import wait
    monkeypatch.setattr(workspace, "DATA", tmp_path / "AppData")
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.ask = lambda *_: True
    w.load(clip["path"])
    wait(app, w)
    saved = w.mixer.cfg()
    w.output.mp4_mode.setCurrentIndex(1)
    w.output.quick_volume_slider.setValue(30)
    assert w.options.quick_original_pct.value() == 30
    assert w.options.quick_volume_slider.value() == 30
    w.options.quick_original_pct.setValue(66)
    assert w.output.quick_original_pct.value() == 66
    assert w.output.quick_volume_slider.value() == 66
    assert "66%" in w.ocr.auto_note.text()
    assert "66%" in w.output.mode_note.text()
    assert w.timing_options(w.studio.cfg())["quick_original_pct"] == 66
    w.output.mp4_mode.setCurrentIndex(0)
    assert w.output.quick_volume_panel.isHidden()
    assert w.options.quick_volume_panel.isHidden()
    assert w.mixer.cfg() == saved
    w.options.mp4_mode.setCurrentIndex(1)
    assert w.output.quick_original_pct.value() == 66
    w.options.quick_original_pct.setValue(30)
    w.options.make_default()
    assert w.workspace.base()["quick_original_pct"] == 30
    assert w.project()["quick_original_pct"] == 30
    pending = process15.begin(w, "export", {"kind": "mp4"})
    w.output.quick_original_pct.setValue(80)
    assert w.workspace.flush(True)
    w.close()
    w = Window()
    w.ask = lambda *_: True
    w.load(clip["path"])
    wait(app, w)
    assert w.output.quick_original_pct.value() == 80
    assert w.options.quick_original_pct.value() == 80
    seen = []
    w.export = lambda kind: seen.append((kind, w.output.quick_original_pct.value()))
    process15.resume(w, str(pending))
    assert seen == [("mp4", 30)]
    state = w.workspace.snapshot()
    state.pop("quick_original_pct")
    w.workspace.apply(state)
    assert w.output.quick_original_pct.value() == 50
    assert w.options.quick_original_pct.value() == 50
    w.close()
