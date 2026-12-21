import json,time
from pathlib import Path
import pytest
from core import narration
from core.video_reader import Job,probe
from core.subtitle_processor import cue
from app.main_window import Window,QApplication
from app import process15,workspace

def test_counts_and_duration(tmp_path):
    path=tmp_path/"voice.mp3"
    path.touch()
    path.with_suffix(".timing.json").write_text(json.dumps({k:[0]*5499 for k in ("original","fitted","pace")}))
    with pytest.raises(ValueError,match="4759.*5499"):
        narration.verify(path,[{}]*4759)
    j=Job()
    j.run=lambda *a,**kw:b"18620.280000"
    with pytest.raises(ValueError,match="MP3 dài"):
        narration.standalone(path,dict(duration=18000),j)
    assert narration.standalone(path,dict(duration=18620.208333),j)==[]
    assert j.standalone_track

def test_retry_quick(tmp_path,monkeypatch):
    monkeypatch.setattr(workspace,"DATA",tmp_path/"data")
    app=QApplication.instance() or QApplication([])
    w=Window()
    errors=[]
    w.alert=errors.append
    w.ask=lambda *_:False
    def wait():
        deadline=time.monotonic()+25
        while w.worker and time.monotonic()<deadline:
            app.processEvents()
            time.sleep(.01)
        assert not w.worker and not errors,errors
    src=tmp_path/"film.mp4"
    mp3=tmp_path/"voice.mp3"
    Job().run(["-f","lavfi","-i","color=s=160x120:r=24:d=3","-f","lavfi","-i","sine=frequency=440:duration=3","-c:v","libx264","-c:a","aac",src])
    Job().run(["-f","lavfi","-i","sine=frequency=880:duration=3",mp3])
    side=mp3.with_suffix(".timing.json")
    side.write_text(json.dumps({k:[1,2] for k in ("original","fitted","pace")}))
    w.load(src)
    wait()
    w.show_rows([cue(.2,1.8,"Xin chào.",approved=True)])
    before=w.editor.rows()
    w.output.name.setText("Film")
    w.output.path.setText(str(tmp_path))
    w.output.refresh_tracks(mp3)
    w.output.mp4_mode.setCurrentIndex(1)
    w.output.quick_original_pct.setValue(30)
    marker=process15.begin(w,"export",dict(kind="mp4",cache=[]))
    process15.resume(w,marker)
    assert not w.worker and marker.is_file()
    w.ask=lambda msg:"Ghép trực tiếp MP3" in msg
    process15.resume(w,marker)
    wait()
    dest=tmp_path/"Film"/"Film_VI.mp4"
    assert probe(dest,Job())["audio"]=="aac"
    assert not list(dest.parent.glob("*transcript*"))
    assert w.editor.rows()==before and mp3.exists() and side.exists() and not marker.exists()
    assert w.output.quick_original_pct.value()==30
    w.close()
