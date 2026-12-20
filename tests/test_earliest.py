from copy import deepcopy
import numpy as np
import soundfile as sf
import pytest
from core.finishing import filter_dialogue
from core.subtitle_processor import cue
from core.auto_timing import align
from core.audio_sync import timeline, SR
from core.video_reader import Job


def pair():
    return [
        dict(cue(12, 13, "I love3 you", 0.98), id=6),
        dict(cue(13, 14, "I love you", 0.68), id=7, anchor=[13, 14], pace=1.15),
    ]


def test_sound(tmp_path):
    rows = pair()
    before = deepcopy(rows)
    [(g, r)] = filter_dialogue(rows)
    assert len(g) == 2 and rows == before
    assert (r["start"], r["end"], r["text"], r["id"]) == (12, 14, "I love you", 6)
    assert "anchor" not in r and "pace" not in r
    audio = tmp_path / "voice.wav"
    sf.write(audio, np.full(SR, 0.15), SR)
    fitted, paths = align([r], [audio], 16, {}, Job())
    dest = tmp_path / "mix.wav"
    timeline(fitted, paths, 16, dest, Job())
    samples, sr = sf.read(dest)
    assert np.flatnonzero(samples)[0] == 12 * sr
    assert np.flatnonzero(samples)[-1] == 13 * sr - 1


def test_vietnamese():
    a = cue(12.125, 13, "Mừng con đã về, về trễ quó nhí!", 0.4)
    b = cue(13, 14, "Mừng con đã về, về trễ quá nhỉ!", 0.99)
    c = dict(b, start=14, end=15)
    [(g, r)] = filter_dialogue([a, b, c])
    assert len(g) == 3 and r["start"] == 12.125 and r["end"] == 15
    assert r["text"] == "Mừng con đã về, về trễ quá nhỉ"
    assert filter_dialogue([r])[0][1] == r


def test_interleaved():
    a, b = pair()
    other = cue(12.8, 12.99, "Xin chào bạn", speaker="B")
    [(g, r), (_, s)] = filter_dialogue([dict(a, end=12.7), other, b])
    assert r["start"] == 12 and r["end"] == 12.8 and s == other


@pytest.mark.parametrize(
    "left,right",
    [
        ("Còn 10 phút nữa", "Còn 11 phút nữa"),
        ("Tôi có 3 con", "Tôi có con"),
        ("Tôi dùng GPT3 rồi", "Tôi dùng GPT rồi"),
        ("Tôi không yêu bạn", "Tôi yêu bạn"),
    ],
)
def test_guard(left, right):
    assert len(filter_dialogue([cue(12, 13, left), cue(13, 14, right)])) == 2


def test_settings():
    a, b = pair()
    assert len(filter_dialogue([a, b], merge=False)) == 2
    assert len(filter_dialogue([a, dict(b, speaker="B")])) == 2
    assert len(filter_dialogue([a, dict(b, start=19, end=20)])) == 2
    [(g, r)] = filter_dialogue([dict(a, text=b["text"]), dict(b, text=a["text"])])
    assert r["text"] == "I love you" and r["start"] == 12


def test_preview_and_undo(monkeypatch):
    from app.main_window import Window, QApplication
    from app.review_dialog import Review

    app = QApplication.instance() or QApplication([])
    w = Window()
    w.ask = lambda *_: True
    rows = pair()
    groups = filter_dialogue(rows)
    preview = Review(w, groups)
    preview.mark(False)
    preview.apply()
    assert preview.result_rows == rows

    def accept(d):
        d.apply()
        return d.result()

    monkeypatch.setattr(Review, "exec", accept)
    w.editor.suggest(rows, groups, "Thanh lọc")
    [r] = w.editor.rows()
    assert r["text"] == "I love you" and r["start"] == 12
    w.editor.undo_review()
    assert [r["start"] for r in w.editor.rows()] == [12, 13]
    w.workspace.flush = lambda *_: True
    w.close()
