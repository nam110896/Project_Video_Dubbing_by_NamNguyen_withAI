import subprocess, json, pytest, shutil
from pathlib import Path
from test_queue30 import ui, spin
from app.auto27 import workflow_steps
from core.subtitle_processor import cue
from config.settings import VOICE


def open_video(ui, clip, tmp_path):
    app, d = ui
    e = d.open(0)
    e.load(shutil.copyfile(clip["path"], tmp_path / "Bài thử.mp4"))
    spin(app, lambda: not e.worker)
    assert e.video
    e.output.path.setText(str(tmp_path))
    return e


def run(ui):
    app, d = ui
    d.run_fifo()
    spin(app, lambda: not d.active and not d.current)
    return d.db.all()[-1]


@pytest.mark.parametrize("changed", [False, True])
def test_mux(ui, clip, tmp_path, changed):
    e = open_video(ui, clip, tmp_path)
    assert [e.mode.itemData(i) for i in range(e.mode.count())] == [
        "full301",
        "ocr",
        "review301",
        "voice",
        "mp4",
        "mux301",
    ]
    e.mode.setCurrentIndex(e.mode.findData("mux301"))
    assert not e.audio301.isHidden()
    with pytest.raises(ValueError, match="MP3"):
        e.submit(False)
    p = tmp_path / "Thu âm.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "sine=duration=8",
            str(p),
        ],
        check=True,
    )
    e.output.refresh_tracks(str(p))
    assert e.audio301.currentData() == str(p)
    e.ask = lambda msg: False
    e.submit(False)
    assert not ui[1].db.all()
    e.ask = lambda msg: True
    e.submit(False)
    if changed:
        p.write_bytes(b"wrong")
    r = run(ui)
    if changed:
        assert r["status"] == "error" and "MP3" in r["note"], r
    else:
        assert (
            r["status"] == "done"
            and Path(r["output"]).suffix == ".mp4"
            and Path(r["output"]).is_file()
        ), r


def test_voice(ui, clip, tmp_path):
    e = open_video(ui, clip, tmp_path)
    e.mode.setCurrentIndex(e.mode.findData("voice"))
    with pytest.raises(ValueError, match="transcript"):
        e.submit(False)
    e.editor.fill([cue(0, 3, "Xin chào Việt Nam.", approved=True)])
    settings = e.workspace.snapshot()
    settings["tts"].update(backend="Piper", voices=dict.fromkeys("ABC", VOICE))
    settings["quick_mp4"] = True
    e.workspace.apply(settings)
    e.submit(False)
    r = run(ui)
    p = Path(r["output"])
    assert r["status"] == "done" and p.suffix == ".mp3" and p.is_file(), r
    app, d = ui
    e = d.open(0, r["source"])
    spin(app, lambda: not e.worker)
    e.mode.setCurrentIndex(e.mode.findData("mux301"))
    idx = e.audio301.findData(str(p))
    assert idx > 0
    e.audio301.activated.emit(idx)
    assert e.output.tracks.currentData() == str(p)
    e.submit(False)
    assert not json.loads(d.db.all()[-1]["config"]).get("standalone301")
    r = run(ui)
    assert r["status"] == "done" and Path(r["output"]).is_file(), r


def test_steps(ui):
    e = ui[1].open(0)
    e.options.checks["ai"].setChecked(False)
    before = e.options.state()
    for route in ["review301", "full301"]:
        e.route301 = route
        steps = workflow_steps(e)
        assert steps["ai"] and steps["render"] == (route == "full301")
    assert e.options.state() == before
    e.close()


@pytest.mark.parametrize("route", ["review301", "full301"])
def test_review_to_output(ui, clip, tmp_path, route, monkeypatch):
    from core import builtin_qwen, local_review

    e = open_video(ui, clip, tmp_path)
    cfg = e.workspace.snapshot()
    cfg["base"].update(ocr="Tesseract", threshold=0.4)
    cfg["tts"].update(backend="Piper", voices=dict.fromkeys("ABC", VOICE))
    cfg["steps"].update(ai=False, polish=False, render=route != "full301")
    cfg["quick_mp4"] = True
    e.workspace.apply(cfg)
    e.route301 = route
    e.deep_model.setCurrentText(builtin_qwen.NAME)
    events = []

    def check(rows, *args):
        events.append(len(rows))
        return [([r], r) for r in rows]

    monkeypatch.setattr(builtin_qwen, "ready", lambda: True)
    monkeypatch.setattr(local_review, "review", check)
    e.ask = lambda msg: False
    e.info = print
    e.alert = print
    e.auto_process()
    spin(ui[0], lambda: not e.worker)
    assert events == [2], e.status.text()
    e.save30()
    assert len(e.editor.rows()) == 2 and list(e.workspace.home.glob("*_transcript.txt"))
    assert bool(list(tmp_path.rglob("*.mp4"))[1:]) == (
        route == "full301"
    ), e.status.text()
    e.close()


@pytest.mark.parametrize("quick", [True, False])
def test_transcript_to_mp3_to_mp4(ui, clip, tmp_path, quick, monkeypatch):
    """The sixth queue route must generate both outputs, never reuse selected MP3."""
    e = open_video(ui, clip, tmp_path)
    e.mode.setCurrentIndex(e.mode.findData("mp4"))
    from app.dashboard30 import QFileDialog
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a: ("", ""))
    from app import import310
    # 3.1.8 asks for the transcript format first; cancel that dialog.
    monkeypatch.setattr(import310, "choose", lambda *a: None)
    assert e.audio301.isHidden() and e.pick301.isHidden()
    e.submit(False)
    assert not ui[1].db.all() and e.tabs.currentIndex() == 2
    e.editor.fill([cue(0, 3, "Xin chào Việt Nam.", approved=True)])
    settings = e.workspace.snapshot()
    settings["tts"].update(backend="Piper", voices=dict.fromkeys("ABC", VOICE))
    settings.update(quick_mp4=quick, quick_original_pct=30)
    e.workspace.apply(settings)
    e.mixer.mode.setCurrentIndex(1)
    old = tmp_path / "old.mp3"
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=duration=8", str(old)],
        check=True,
    )
    e.output.refresh_tracks(str(old))
    assert e.output.tracks.currentData() == str(old)
    e.submit(False)
    record = ui[1].db.all()[-1]
    cfg = json.loads(record["config"])
    assert record["mode"] == "mp4" and cfg["track"] is None
    assert cfg["text"] and "cleaning302" not in cfg
    assert cfg["settings"]["quick_original_pct"] == 30
    r = run(ui)
    p = Path(r["output"])
    assert r["status"] == "done" and p.suffix == ".mp4" and p.is_file(), r
    tracks = list(p.parent.glob("*.mp3"))
    assert len(tracks) == 1 and tracks[0] != old
    assert tracks[0].with_suffix(".timing.json").is_file()
    assert not (p.parent / (record["name"] + "_transcript.txt")).exists()
    assert old.is_file()


def test_voice_checkpoint_confirmation():
    """Resume's own prompt must be accepted by the non-interactive FIFO runner."""
    from types import SimpleNamespace
    from app.runner30 import Runner
    r = SimpleNamespace(cfg={}, error30="")
    assert Runner.ask(r, "Piper • NamMinh • 1/2 dòng có sẵn.\n"
                         "Cần 1 lượt tạo câu riêng biệt. Sau đó sẽ căn và ghép lại âm thanh.\n"
                         "Tiếp tục • Tạo thẳng MP4?")
    assert not Runner.ask(r, "Dữ liệu đã thay đổi. Khôi phục bảng và cài đặt giọng lúc dừng?")
    assert not Runner.ask(r, "Gửi các câu chưa lưu đến dịch vụ tính phí?")
