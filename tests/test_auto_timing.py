from core.auto_timing import align, bounded, duration, ms
from core.video_reader import Job
from core.subtitle_manager import validate
from core.audio_sync import timeline
import numpy as np
import soundfile as sf
import pytest


def run(tmp_path, spans, times, total, **opts):
    rows = [dict(text="Xin chào", start=a, end=b) for a, b in spans]
    paths = []
    for i, d in enumerate(times):
        path = tmp_path / f"giọng {i}.wav"
        sf.write(path, 0.1 * np.sin(np.arange(24000 * d) * 0.1) + 0.12, 24000)
        paths.append(path)
    result, clips = align(rows, paths, total, opts, Job())
    validate(result, total)
    assert align(result, paths, total, opts, Job())[0] == result
    for r, p in zip(result, clips):
        assert r["pace"] <= 1.35
        assert ms(r["end"]) - ms(r["start"]) >= duration(p)
    return result, clips


def test_free(tmp_path):
    rows, _ = run(tmp_path, [(5, 13)], [10], 18)
    assert (rows[0]["start"], rows[0]["end"], rows[0]["pace"]) == (4, 14, 1)


@pytest.mark.parametrize("size,speed", [(9, 1.25), (11, 1.35)])
def test_speed(tmp_path, size, speed):
    rows, _ = run(tmp_path, [(5, 13)], [size], 20, reach=0)
    assert rows[0]["pace"] == speed


def test_neighbours(tmp_path):
    rows, _ = run(tmp_path, [(5, 8), (8, 16), (16, 19)], [3, 14, 3], 25)
    a, b, c = rows
    assert a["start"] < 5 and c["start"] > 16 and b["pace"] == 1.35
    assert a["end"] <= b["start"] and b["end"] <= c["start"]


def test_exact_limit():
    assert bounded([0, 1000], [0, 1000], [7000, 1000], 20000) == [0, 7000]
    assert bounded([0, 1000], [0, 1000], [7001, 1000], 20000) == [0, 7000]


def test_overlap(tmp_path):
    rows, p = run(tmp_path, [(0, 1), (1, 3)], [12, 2], 20, rate=1.35)
    assert rows[1]["start"] == 7 and rows[0]["end"] == 12
    dest = tmp_path / "sum.wav"
    timeline(rows, p, 20, dest, Job())
    x, _ = sf.read(dest)
    assert x[7 * 24000 : 9 * 24000].mean() > 0.22
    a, b = run(tmp_path, [(0, 1), (1, 3)], [12, 2], 20, rate=1.35, overlap=False)[0]
    assert a["end"] <= b["start"]


def test_tail(tmp_path):
    rows, _ = run(tmp_path, [(0, 1), (1, 2)], [16, 1], 2, rate=1.35)
    assert rows[-1]["end"] >= 16


def test_gui_timing(clip, rows):
    from app.main_window import Window, QApplication

    app = QApplication.instance() or QApplication([])
    w = Window()
    w.video = clip
    w.show_rows(rows)
    cfg = w.studio.cfg()
    assert cfg["high"] == 1.35 and cfg["overlap"]
    fitted = [dict(r, anchor=[r["start"], r["end"]], pace=1.25) for r in rows]
    w.show_timing(rows, fitted)
    assert w.editor.rows()[0]["anchor"] == fitted[0]["anchor"]
    w.editor.table.item(0, 1).setText("00:00:00,010")
    assert "anchor" not in w.editor.rows()[0]
    w.close()
