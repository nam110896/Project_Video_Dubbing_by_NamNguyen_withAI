import pytest
from core.audio_sync import *
from core.video_reader import Job
from core.subtitle_processor import cue


def test_sync(voices, work):
    p = work / "line.wav"
    timeline([cue(1, 4, "Xin chào")], voices[:1], 5, p, Job())
    a, s = sf.read(p)
    assert not a[:s].any() and a[s : 4 * s].any() and not a[4 * s :].any()
    dur = sf.info(str(voices[0])).duration
    # A narrow slot may overlap its neighbour. Preserve the whole line, capped at 1.35x.
    fast = fit(voices[0], 0.05, 0.85, 1.2, Job())
    assert len(fast) / s == pytest.approx(dur / 1.2, abs=.08)
    capped = fit(voices[0], 0.05, 0.85, 2.0, Job())
    assert len(capped) / s == pytest.approx(dur / 1.35, abs=.08)
    assert len(fit(voices[0], dur / 1.1, 0.85, 1.2, Job())) < dur * s
