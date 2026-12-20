from core.video_exporter import export
from core.video_reader import Job, probe
from core.audio_mixer import mix
import soundfile as sf
import pytest, json


@pytest.mark.parametrize(
    "fast,normalize", [(True, False), (False, False), (True, True), (False, True)]
)
def test_fast(clip, rows, voices, opt, tmp_path, fast, normalize):
    events = []
    j = Job(lambda f, s: events.append(s))
    src = tmp_path / "input.mp4"
    j.run(
        [
            "-i",
            clip["path"],
            "-f",
            "lavfi",
            "-i",
            "sine=duration=8",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            src,
        ]
    )
    v = probe(src, j)
    opt.update(fast_export=fast, normalize=normalize)
    dest = tmp_path / "result"
    p = export(v, rows, voices, opt, dest, "Lời thoại", j)
    assert list(dest.iterdir()) == [p]
    assert any("Giữ nguyên hình" in s for s in events)
    track = json.loads(
        j.run(["-select_streams", "a:0", "-show_streams", "-of", "json", p], True)
    )["streams"][0]
    assert int(track["sample_rate"]) == (24000 if fast else 44100)
    assert track["channels"] == 2 and abs(float(track["duration"]) - 8) < 0.1
    preview = tmp_path / "preview.wav"
    mix(v, rows, voices, opt, tmp_path, preview, j, offset=1, preview=True)
    assert abs(sf.info(preview).duration - 7) < 0.1
