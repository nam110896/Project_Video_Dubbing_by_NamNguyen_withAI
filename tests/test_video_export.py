from core.video_reader import Job, probe, Cancelled
from core.video_exporter import export
from core.subtitle_processor import cue
import soundfile as sf, pytest


def test_dubbed(clip, rows, voices, opt, work):
    group = export(clip, rows, voices, opt, work, "test", Job())
    assert probe(group, Job())["audio"] == "aac"
    assert group.is_file() and not list(work.glob("test*.wav"))
    assert export(clip,rows,voices,opt,work,"test",Job())!=group
    assert not clip["audio"]


def test_mix(clip, rows, voices, opt, work):
    j = Job()
    p = work / "music.mp4"
    j.run(
        [
            "-i",
            clip["path"],
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=330:duration=8",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            p,
        ]
    )
    group = export(probe(p, j), rows, voices, opt, work, "mix", j)
    j.run(["-i",group,work/"decoded.wav"])
    audio, sr = sf.read(work / "decoded.wav")
    assert 0.001 < abs(audio[: sr // 2]).max() < 0.5
    assert abs(audio).max() < 1


def test_long(work, voices, opt):
    p = work / "long.mp4"
    j = Job()
    j.run(["-f", "lavfi", "-i", "color=s=64x48:r=1:d=1800", "-c:v", "libx264", p])
    v = probe(p, j)
    folder = export(v, [cue(1795, 1799, "Xin chào")], voices[:1], opt, work, "long", j)
    assert probe(folder, j)["duration"] == 1800


def test_cancel(clip, rows, voices, opt, work):
    j = Job(lambda f, msg: j.cancel())
    with pytest.raises(Cancelled):
        export(clip, rows, voices, opt, work, "cancel", j)
    assert not list(work.glob(".dub-*"))
