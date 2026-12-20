from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
from core.export_names import safe_name, available_file
from core.video_exporter import export
from core.media21 import render
from core.subtitle_manager import read_txt
from core.subtitle_processor import cue
from core.video_reader import Job, probe, Cancelled


def test_names(tmp_path):
    assert safe_name("Phim A") == "Phim A"
    assert safe_name("CON") == "_CON"
    assert safe_name("a/b") == "a_b"
    p = tmp_path / "Phim A_transcript.txt"
    p.write_text("old")
    assert available_file(p).name == "Phim A_transcript (2).txt"


def test_two_real_export_engines(clip, opt, tmp_path):
    rows = [dict(cue(1, 3, "Chào bạn.", approved=True), id=17)]
    voice = tmp_path / "voice.wav"
    sf.write(voice, np.sin(np.arange(16000) * 0.05) * 0.1, 16000)
    name = "Phim A"
    out = tmp_path / "output"
    p = export(clip, rows, [voice], opt, out, name, Job())
    assert p == out / name / "Phim A_VI.mp4"
    txt = p.parent / "Phim A_transcript.txt"
    assert read_txt(txt)[0]["text"] == "Chào bạn."
    assert read_txt(txt)[0]["start"] == 1
    assert read_txt(txt)[0]["id"] == 17
    first = txt.read_bytes()
    c = dict(codec="libx264", resolution="Gốc", fps="Gốc", audio=128, video=1200)
    p2, _ = render(clip, rows, [voice], dict(opt, pause=0, loud=False), c, out / "Phim A.mp4", Job())
    assert p2 == out / "Phim A (2)" / "Phim A_VI.mp4"
    assert {x.name for x in p2.parent.iterdir()} == {"Phim A_VI.mp4", "Phim A_transcript.txt"}
    assert txt.read_bytes() == first
    for video in (p, p2):
        meta = probe(video, Job())
        assert meta["audio"] == "aac"
        assert abs(meta["duration"] - clip["duration"]) < 0.3


def test_cancelled_publish(tmp_path):
    from core.export_names import publish_mp4
    p = tmp_path / "stage"
    p.mkdir()
    video = p / "video.mp4"
    video.write_bytes(b"placeholder")
    j = Job()
    j.cancel()
    with pytest.raises(Cancelled):
        publish_mp4(video, [cue(1, 2, "Chào")], tmp_path, "Phim A", j)
    assert not (tmp_path / "Phim A").exists()


def test_gui_names(clip, tmp_path, monkeypatch):
    from app.main_window import Window, QApplication
    from PySide6.QtWidgets import QFileDialog
    app = QApplication.instance() or QApplication([])
    w = Window()
    w.video = clip
    w.output.name.setText("Phim A")
    w.output.path.setText(str(tmp_path))
    w.editor.fill([dict(cue(1, 3, "Chào bạn", approved=True), id=1)])
    seen = []
    def choose(*args):
        path = Path(args[2])
        seen.append(path.name)
        return str(path), ""
    monkeypatch.setattr(QFileDialog, "getSaveFileName", choose)
    w.editor.write_txt()
    w.editor.write_txt()
    w.editor.write()
    assert seen == ["Phim A_transcript.txt", "Phim A_transcript (2).txt", "Phim A_transcript.srt"]
    assert read_txt(tmp_path / seen[0])[0]["text"] == "Chào bạn"
    w.close()


def test_deep_named_files(clip, tmp_path):
    from core.deep import process
    path, rows, warn = process(tmp_path, clip, (0, .75, 1, 1), "Tesseract", 2, .1, None, "", Job(), steps=dict(first=True, second=True, ai=False))
    film = Path(clip["path"]).stem
    assert rows and not warn
    for suffix in ["_raw_ocr.txt", "_cleaned_ocr.txt", "_transcript.txt", "_transcript.srt", "_review.txt"]:
        assert (path / (film + suffix)).is_file()
    assert len(read_txt(path / (film + "_transcript.txt"))) == len(rows)
