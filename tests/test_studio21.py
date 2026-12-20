from core.media21 import *
from core.video_reader import Job
from core import lab
from core.subtitle_processor import cue
from tts.tts_cache import plan
from tts.voice_manager import generate
import pytest, cv2

cfg = dict(codec="libx264", resolution="Gốc", fps="Gốc", audio=128, video=1200)


def test_large(tmp_path):
    text = "".join(
        f"{i}\r\n00:00:01,000 --> 00:00:02,000\r\n[Vai C] Hello {i}\r\n\r\n"
        for i in range(1, 12006)
    )
    doc = lab.Document(text)
    for i in range(0, len(doc.rows), 100):
        lab.write(
            tmp_path,
            doc.key,
            "manual",
            {r["id"]: ("Chào " + str(r["id"]), 4) for r in doc.rows[i : i + 100]},
        )
    vals = {n: v for n, (v, s) in lab.fetch(tmp_path, doc.key, "manual").items()}
    assert len(vals) == 12005 and doc.render(vals) == text.replace("Hello", "Chào")
    del vals[12]
    with pytest.raises(ValueError):
        doc.render(vals)
    repaired=lab.Document(text.replace("2\r\n00:","1\r\n00:",1))
    assert len(set(r['id'] for r in repaired.rows))==12005

def test_join(tmp_path):
    j = Job()
    paths = []
    for i, col in enumerate(["blue", "red", "lime", "red"]):
        p = tmp_path / (f"phim '{i}.mp4" if i != 3 else "x.avi")
        args = ["-f", "lavfi", "-i", f"color={col}:s=320x240:r=12:d=1"]
        if i == 3:
            args += ["-vf", "scale=200:100", "-c:v", "mpeg4"]
        else:
            args += ["-f", "lavfi", "-i", "sine=d=1", "-c:a", "aac", "-c:v", "libx264"]
        j.run(args + [p])
        paths.append(p)
    for fast in (True, False):
        x = merge(
            [paths[2], paths[0], paths[1 if fast else 3]],
            tmp_path / "out.mp4",
            cfg,
            fast,
            j,
        )
        cap = cv2.VideoCapture(str(x))
        for i, n in enumerate([1, 0, 2]):
            cap.set(cv2.CAP_PROP_POS_MSEC, i * 1000 + 500)
            ok, img = cap.read()
            assert ok and img.mean((0, 1)).argmax() == n
        cap.release()
    with pytest.raises(ValueError):
        merge(paths, tmp_path / "bad.mp4", cfg, True, j)


def test_piper21(clip, config, tmp_path):
    j = Job()
    rows = [dict(cue(1, 4, "Xin chào Việt Nam."), id=7)]
    tasks, q = plan(rows, config)
    paths = generate(tasks, {}, j, dict(generated=0, failed=0, cached=0), q["chars"])
    opt = dict(
        mode=3,
        original=0.3,
        voice=1,
        dialog=0.6,
        music=0.8,
        fade=0,
        low=0.85,
        high=1.35,
        normalize=False,
        pause=0.05,
        loud=True,
    )
    p, peak = render(clip, rows, paths, opt, cfg, tmp_path / "piper.mp4", j)
    assert 0 < peak < 1
    long_file, _ = render(clip, [dict(rows[0], end=1.1)], paths, opt, cfg, tmp_path / "long.mp4", j)
    assert long_file.is_file()


def test_ocr21(clip, tmp_path):
    from core.deep import process

    w, rows, msg = process(
        tmp_path, clip, (0, 0.75, 1, 1), "Tesseract", 2, 0.1, None, lab.q.NAME, Job()
    )
    assert len(list(w.glob("*.srt"))) == 3 and len(rows) >= 1


def test_mdx21(clip, config, tmp_path):
    from core import separate

    if not os.getenv("LIVE_MDX"):
        pytest.skip("MDX not provided")
    separate.MODEL = Path(os.environ["LIVE_MDX"])
    j = Job()
    p = tmp_path / "tone.mp4"
    j.run(
        [
            "-i",
            clip["path"],
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=540:duration=8",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            p,
        ]
    )
    v = probe(p, j)
    rows = [dict(cue(1, 4, "Xin chào."), id=7)]
    tasks, q = plan(rows, config)
    paths = generate(tasks, {}, j, dict(generated=0, failed=0, cached=0), q["chars"])
    opt = dict(
        mode=4,
        original=0.3,
        voice=1,
        dialog=0.6,
        music=0.8,
        fade=0,
        low=0.85,
        high=1.35,
        normalize=False,
        pause=0,
        loud=False,
    )
    p, peak = render(v, rows, paths, opt, cfg, tmp_path / "mdx.mp4", j)
    assert 0 < peak < 1


def test_missing21(tmp_path):
    with pytest.raises(ValueError, match="Không tìm thấy"):
        inspect(tmp_path / "oops.mp4", Job())
    with pytest.raises(ValueError, match="chồng lấn"):
        audit(
            [dict(cue(0, 2, "Xin chào."), id=1), dict(cue(1, 3, "Xin lỗi."), id=2)],
            dict(duration=4),
        )


def test_lab_structure21():
    for text in [
        "012 | 00:00:02,100 --> 00:00:03,200 | Vai A | Hello",
        "\ufeff12\r\n00:00:02,100 --> 00:00:03,200\r\n[Vai A] Hello\r\n\r\n",
        "12\tHello\n",
    ]:
        d = lab.Document(text)
        assert d.render({12: "Chào"}) == text.replace("Hello", "Chào")


def test_mix_gains21(tmp_path):
    from core.audio_mixer import mix

    j = Job()
    p = tmp_path / "tone.mp4"
    j.run(
        [
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=380:duration=2:sample_rate=44100",
            "-ac",
            2,
            "-c:a",
            "aac",
            p,
        ]
    )
    voice = tmp_path / "quiet.wav"
    sf.write(voice, np.zeros(22050), 44100)
    v = dict(duration=2, path=str(p), audio="aac")
    original = tmp_path / "orig.wav"
    j.run(["-i", p, original])
    opt = dict(
        mode=3,
        original=0.3,
        voice=1,
        dialog=0.6,
        music=0.8,
        fade=0,
        low=0.85,
        high=1.35,
        normalize=False,
    )
    out = tmp_path / "test.wav"
    mix(v, [cue(0.5, 1.2, "Hi")], [voice], opt, tmp_path, out, j)
    a = sf.read(out)[0]
    b = sf.read(original)[0]
    for s in [12000, 30000, 65000]:
        assert abs(np.std(a[s : s + 9000]) / np.std(b[s : s + 9000]) - 0.3) < 0.01
