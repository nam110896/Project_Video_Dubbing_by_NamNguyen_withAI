import time
from pathlib import Path
import pytest
from app.main_window import Window, QApplication
from core.subtitle_processor import cue
from core.video_reader import Job, probe
from core.narration import readers, selected
from core.local_review import safe_revision


def wait(app,w):
    limit = time.monotonic()+60
    while w.worker and time.monotonic()<limit:
        app.processEvents()
        time.sleep(.01)
    assert not w.worker
    assert not w.errors, list(map(str,w.errors))


@pytest.fixture(autouse=True)
def isolated_workspace(tmp_path,monkeypatch):
    from app import workspace
    monkeypatch.setattr(workspace,"DATA",tmp_path/"data")

def open_window(app,clip,tmp_path):
    w=Window()
    w.errors=[]
    w.alert=w.errors.append
    w.ask=lambda text: text.startswith("Cập nhật hồ sơ")
    w.show()
    w.load(clip["path"])
    wait(app,w)
    w.output.path.setText(str(tmp_path))
    w.output.name.setText("Phim A")
    w.importer.set_roi((.05,.70,.95,.98),True)
    return w


def test_reader():
    assert readers([cue(1,2,"Chào")],{"voices":{"A":"vi-VN-NamMinhNeural"}})=="NamMinh"
    assert safe_revision("Anh không đi.","Anh đi.")=="Anh không đi."
    assert safe_revision("Tôi có 5 đồng.","Tôi có 6 đồng.")=="Tôi có 5 đồng."
    assert safe_revision("Tôi đag đi.","Tôi đang đi.")=="Tôi đang đi."


def test_tracks(clip,tmp_path):
    app=QApplication.instance() or QApplication([])
    w=open_window(app,clip,tmp_path)
    w.editor.fill([dict(cue(1,4,"Xin chào bạn.",approved=True),id=1)])
    w.studio.backend.setCurrentText("VieNeu-TTS")
    w.studio.nano_mode.setCurrentIndex(1)
    for voice in ["Adam","Minh Quân"]:
        w.studio.voices["A"].setCurrentText(voice)
        w.generate(False)
        wait(app,w)
        assert Path(w.output.tracks.currentData()).name=="Phim A_"+voice.replace(" ","")+".mp3"
    assert w.output.tracks.count()==3
    w.studio.backend.setCurrentText("Piper")
    w.options.checks["polish"].setChecked(True)
    w.options.make_default()
    w.output.tracks.setCurrentIndex(w.output.tracks.findText("Phim A_Adam.mp3"))
    assert w.output.tracks.currentIndex()>0
    with pytest.raises(ValueError):
        selected(w.output.tracks.currentData(),[cue(1,4,"Khác")],clip,Job())
    w.export("mp4")
    wait(app,w)
    assert probe(tmp_path/"Phim A"/"Phim A_VI.mp4",Job())["audio"]=="aac"
    import subprocess, numpy as np
    def decoded(name):
        return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(tmp_path/"Phim A"/name),"-ac","1","-ar","24000","-f","f32le","-"]),dtype="f")[:192000]
    assert np.corrcoef(decoded("Phim A_Adam.mp3"),decoded("Phim A_VI.mp4"))[0,1] > .98
    assert not list(tmp_path.rglob("*_thong_tin.txt"))
    w.workspace.flush(True)
    w.close()
    w=open_window(app,clip,tmp_path)
    assert w.options.state()["polish"]
    assert w.output.tracks.currentText()=="Phim A_Adam.mp3"
    w.close()


def test_auto(clip,tmp_path):
    app=QApplication.instance() or QApplication([])
    w=open_window(app,clip,tmp_path)
    w.editor.fill([])
    w.ocr.engine.setCurrentText("Tesseract")
    w.studio.backend.setCurrentText("Piper")
    for k in ["ai","polish","first","second"]:
        w.options.checks[k].setChecked(False)
    w.options.checks["render"].setChecked(True)
    w.auto_process()
    wait(app,w)
    p=tmp_path/"Phim A"
    assert (p/"Phim A_VI.mp4").exists()
    assert len(list(p.glob("*.mp3")))==1
    assert "Auto Process" in (p/"Phim A_thong_tin.txt").read_text("utf8")
    w.close()
