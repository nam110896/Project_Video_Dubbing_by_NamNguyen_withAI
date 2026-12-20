from core.no_ids import update
from core.subtitle_processor import cue
from core.subtitle_manager import read_srt
from core.media21 import audit
from core.video_reader import Job
from app.main_window import QApplication, Window
from tts.multi import VIE, EDGE, SAMPLE, voices
from tts.voice_manager import generate
from tts.tts_cache import plan
import pytest, soundfile as sf


def test_free(tmp_path):
    p = tmp_path / "a.srt"
    p.write_text(
        "42\n00:00:00,000 --> 00:00:01,000\na\n\n42\n00:00:01,000 --> 00:00:03,000\nb\n\n00:00:03,000 --> 00:00:04,000\nc"
    )
    rows = read_srt(p)
    assert len(rows) == 3
    rows[0].pop("id")
    rows[1]["speaker"] = "B"
    audit(rows, dict(duration=4))
    out = update("xin\nchào\nbạn", rows)
    assert out[1]["text"] == "chào" and out[1]["speaker"] == "B"
    out = update("00:00:01,000 --> 00:00:03,000 | Câu sửa.", rows)
    assert out[1]["text"] == "Câu sửa." and out[0] == rows[0]
    with pytest.raises(ValueError):
        update("chào", rows)


def test_settings():
    a = QApplication.instance() or QApplication([])
    from PySide6.QtWidgets import QComboBox

    w = Window()
    w.show()
    w.tabs.setCurrentIndex(8)
    a.processEvents()
    panel = w.options
    combo = panel.findChildren(QComboBox)[0]
    combo.setCurrentText(EDGE)
    assert len(voices(EDGE)) == 2 and w.studio.voices["A"].count() == 2
    combo.setCurrentText(VIE)
    assert w.studio.voices["A"].count() == 11
    panel.checks["ai"].setChecked(False)
    panel.rect[1].setValue(66)
    panel.make_default()
    w.tabs.setCurrentIndex(9)
    a.processEvents()
    assert w.audition.sample.text() == SAMPLE and w.audition.voice.count() == 11
    w.close()
    w = Window()
    assert not w.options.state()["ai"] and w.player.view.roi[1] == 0.66
    w.close()


def test_three_roles(tmp_path):
    cfg = dict(
        backend=VIE,
        voices=dict(A="Mỹ Duyên", B="Adam", C="Đức Trí"),
        rate=1,
        pitch=0,
        dict="",
        price=0,
    )
    tasks, q = plan(
        [cue(i, i + 1, SAMPLE, speaker=k) for i, k in enumerate("ABC")], cfg, tmp_path
    )
    files = generate(
        tasks, {}, Job(), dict(generated=0, failed=0, cached=0), q["chars"]
    )
    assert all(sf.info(str(f)).duration > 0 for f in files)
    assert len({f.read_bytes() for f in files}) == 3


def test_deep_off(clip, tmp_path):
    from core.deep import process

    _, rows, warn = process(
        tmp_path,
        clip,
        (0, 0.75, 1, 1),
        "Tesseract",
        2,
        0.1,
        None,
        "",
        Job(),
        steps=dict(first=False, ai=False, second=False),
    )
    assert len(rows) == 2 and not warn
