import pytest
from core.audio_sync import *
from core.video_reader import Job
from core.subtitle_processor import cue


def test_sync(voices, work):
    p = work / "line.wav"
    timeline([cue(1, 4, "Xin chào")], voices[:1], 5, p, Job())
    a, s = sf.read(p)
    assert not a[:s].any() and a[s : 4 * s].any() and not a[4 * s :].any()
    with pytest.raises(ValueError):
        fit(voices[0], 0.05, 0.85, 1.2, Job())
    dur = sf.info(str(voices[0])).duration
    assert len(fit(voices[0], dur / 1.1, 0.85, 1.2, Job())) < dur * s
