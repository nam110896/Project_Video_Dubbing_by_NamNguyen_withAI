import numpy as np, soundfile as sf

from core import audio_sync
from core.video_reader import Job


def peak(path):
    return float(np.abs(audio_sync.fit(path, 1.6, 0.85, 1.35, Job())).max())


def write(path, level):
    sf.write(path, np.full(48000, level, dtype="float32"), 24000)


def test_regenerated_voice_is_not_replaced_by_old_fit(tmp_path):
    line = tmp_path / "line.wav"
    write(line, 0.2)
    assert abs(peak(line) - 0.2) < 0.03
    write(line, 0.8)
    assert abs(peak(line) - 0.8) < 0.08


def test_unchanged_voice_reuses_fit(tmp_path):
    line = tmp_path / "line.wav"
    write(line, 0.2)
    peak(line)
    before = {p.name: p.stat().st_mtime_ns for p in tmp_path.glob("*.fit.wav")}
    peak(line)
    assert before == {p.name: p.stat().st_mtime_ns for p in tmp_path.glob("*.fit.wav")}
    assert len(before) == 1
