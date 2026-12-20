import pytest, time, hashlib, json
from pathlib import Path
from core import local229 as st, drive229 as gd
from core.trim229 import trim
from core.video_reader import Job, probe


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "DATA", tmp_path)


def test_safe(tmp_path):
    p, q, i, x = [tmp_path / n for n in ("a.mp4", "b.mp4", "in.srt", "extra.txt")]
    for f in [p, q, i, x]:
        f.write_bytes(b"file")
    st.remember(p, q, i)
    st.protect(i)
    plan = st.inventory()
    assert set(plan) == {p, q}
    q.write_bytes(b"changed")
    assert st.remove(plan) == ([p], [q])
    assert q.exists() and i.exists() and x.exists()
    assert not st.inventory()


def test_link(tmp_path):
    p = tmp_path / "a"
    p.write_text("ok")
    q = tmp_path / "b"
    q.symlink_to(p)
    st.remember(q)
    assert not st.inventory()


def test_report(tmp_path):
    d = tmp_path / "X"
    d.mkdir()
    mp = d / "X_VI.mp4"
    mp.write_bytes(b"x")
    report = d / "X_thong_tin.txt"
    report.write_text("Quy trình • X\nTần suất OCR • 2\n(1 byte)\nBản đọc • a")
    assert set(st.inventory([tmp_path])) == {mp, report}
    mp.write_bytes(b"xx")
    assert not st.inventory([tmp_path])


def test_cache(tmp_path):
    p = tmp_path / "voices" / ("a" * 64 + ".wav")
    p.parent.mkdir()
    p.touch()
    assert p in st.inventory()
    st.protect(p)
    assert not st.inventory(session={p: st.identity(p)})


def test_urls():
    assert gd.web_folder("") == gd.WEB
    url = "https://drive.google.com/drive/u/0/folders/abcd?authuser=0"
    assert gd.web_folder(url) == url
    with pytest.raises(ValueError):
        gd.web_folder("https://notdrive.google.com/drive/folders/abc")
    with pytest.raises(ValueError):
        gd.location(url)


def test_copy(tmp_path):
    root = tmp_path / "My Drive" / "Phim_Movie"
    root.mkdir(parents=True)
    p = tmp_path / "Tiếng Việt.mp4"
    p.write_bytes(b"abc")
    dest, identity = gd.verify(str(root))
    assert not list(root.iterdir())
    for _ in range(2):
        gd.deliver(p, dest, identity, Job())
    assert (
        (root / p.name).read_bytes()
        == p.read_bytes()
        == (root / "Tiếng Việt (2).mp4").read_bytes()
    )
    assert "đã nằm" in gd.deliver(root / p.name, dest, identity, Job())
    with pytest.raises(ValueError):
        gd.deliver(p, dest, "wrong", Job())
    root.rename(tmp_path / "offline")
    with pytest.raises(ValueError):
        gd.deliver(p, dest, identity, Job())
    assert not root.exists()


def test_cancel_copy(tmp_path):
    from core.video_reader import Cancelled

    root = tmp_path / "test"
    root.mkdir()
    dest, identity = gd.verify(str(root))
    p = tmp_path / "original.mp4"
    p.write_bytes(b"abc")
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        gd.deliver(p, dest, identity, j)
    assert p.exists() and not list(root.iterdir())


@pytest.fixture
def movie(tmp_path):
    p = tmp_path / "Phim gốc.mp4"
    j = Job()
    j.run(
        [
            "-f",
            "lavfi",
            "-i",
            "testsrc2=d=4:size=160x120:rate=25",
            "-f",
            "lavfi",
            "-i",
            "sine=duration=4",
            "-c:v",
            "libx264",
            "-g",
            "25",
            "-c:a",
            "aac",
            p,
        ]
    )
    return probe(p, j)


@pytest.mark.parametrize("fast", [False, True])
def test_cut(tmp_path, movie, fast):
    p = tmp_path / "trim.mp4"
    out, d = trim(movie, 1, 3, p, fast, Job())
    assert p in st.inventory() and out == p and abs(d - 2) < 0.3
    with pytest.raises(ValueError):
        trim(movie, 1, 3, p, fast, Job())
    with pytest.raises(ValueError):
        trim(movie, 2, 1, p, fast, Job())
    assert Path(movie["path"]).exists()


def test_gui(tmp_path, movie, monkeypatch):
    from app.main_window import Window, QApplication
    from app import workspace

    monkeypatch.setattr(workspace, "DATA", tmp_path)
    a = QApplication.instance() or QApplication([])
    w = Window()
    w.ask = lambda s: False
    errors = []
    w.alert = errors.append
    w.info = errors.append

    def wait():
        limit = time.time() + 15
        while w.worker and time.time() < limit:
            a.processEvents()
            time.sleep(0.01)
        assert not w.worker and not errors, errors

    assert w.tabs.count() == 14 and w.tabs.tabText(13) == "Đọc sách"
    w.load(movie["path"])
    wait()
    assert w.cutter.b.text() == "00:00:04.000"
    remote = tmp_path / "My Drive"
    remote.mkdir()
    w.cloud.dest.setText(str(remote))
    w.ask = lambda _: True
    w.cloud.verify()
    wait()
    w.ask = lambda _: False
    assert w.cloud.saved() == str(remote)
    assert str(remote) in w.cloud.pref.value("protected", [], type=list)
    src = tmp_path / "export.mp4"
    src.write_bytes(b"movie")
    w.cloud.auto.setChecked(True)
    w.cloud.complete(src, True)
    wait()
    assert (remote / src.name).read_bytes() == src.read_bytes()
    w.cloud.auto.setChecked(False)
    w.cloud.quick.setChecked(True)
    assert w.cloud.auto.isChecked()
    w.cloud.auto.setChecked(False)
    assert not w.cloud.quick.isChecked()
    w.cloud.pref.remove("folder")
    p = tmp_path / "out.mp4"
    p.touch()
    st.remember(p)
    c = tmp_path / "voice.wav"
    c.touch()
    w.generated_files[c] = st.identity(c)
    w.cloud.manual.setChecked(False)
    w.cloud.clean.setChecked(True)
    w.cloud.complete(p)
    wait()
    assert p.exists() and not c.exists()
    w.workspace.flush(True)
    w.reset_process(st.inventory())
    wait()
    assert (
        Path(movie["path"]).exists()
        and not p.exists()
        and not w.video
        and not w.workspace.busy
    )
    w.close()


def test_manual_export(tmp_path, movie, monkeypatch):
    from app.main_window import Window, QApplication, QFileDialog
    from app import workspace
    from core.subtitle_processor import cue

    monkeypatch.setattr(workspace, "DATA", tmp_path)
    a = QApplication.instance() or QApplication([])
    w = Window()
    w.ask = lambda s: False
    errors = []
    w.alert = errors.append

    def wait():
        limit = time.time() + 20
        while w.worker and time.time() < limit:
            a.processEvents()
            time.sleep(0.01)
        assert not w.worker and not errors, errors

    w.load(movie["path"])
    wait()
    w.show_rows([cue(0.25, 2, "Xin chào.", approved=True)])
    mp3 = tmp_path / "input.mp3"
    Job().run(["-f", "lavfi", "-i", "sine=duration=4", mp3])
    w.output.path.setText(str(tmp_path))
    w.output.name.setText("Kết quả")
    w.output.refresh_tracks(mp3)
    project = tmp_path / "saved.json"
    monkeypatch.setattr(
        QFileDialog, "getSaveFileName", lambda *args: (str(project), "")
    )
    w.save()
    assert project.exists()
    w.cloud.manual.setChecked(False)
    w.export("mp4")
    wait()
    target = tmp_path / "Kết quả" / "Kết quả_VI.mp4"
    assert target in st.inventory()
    assert mp3.exists() and Path(movie["path"]).exists()
    w.close()
