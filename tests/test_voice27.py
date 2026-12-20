import pytest
from pathlib import Path
import numpy as np
import soundfile as sf
from core.video_reader import Job, Cancelled
from tts import multi, voice_manager as vm
from tts.tts_cache import plan, valid

def config(kind="VieNeu-TTS",workers=5,steps=16):
    return dict(backend=kind,dict="",voices={"A":"Minh Quân" if kind=="VieNeu-TTS" else "vi-VN-NamMinhNeural"},rate=1.,pitch=0,price=0,nano_workers=workers,nano_steps=steps)

def rows(*texts):
    return [dict(text=x,speaker="A") for x in texts]

def stats():
    return dict(cached=0,generated=0,requests=0,failed=0,retried=0)

def test_cache_workers_preserve(tmp_path):
    r=rows("Xin chào!")
    a,_=plan(r,config(workers=1),tmp_path)
    b,_=plan(r,config(workers=5),tmp_path)
    c,_=plan(r,config(steps=8),tmp_path)
    assert a[0][0]==b[0][0] and c[0][0]!=a[0][0]

def test_edge_silence(tmp_path):
    p=tmp_path/"pause.wav"
    multi.Edge(Job()).speak("...",dict(voice="vi-VN-NamMinhNeural",rate=1),p)
    x,sr=sf.read(p)
    assert sr==24000 and len(x)==3600 and not x.any()

def test_parallel_real(tmp_path):
    r=rows("Lý công công!", "Cẩn thận!", "Lý công công!")
    task,q=plan(r,config(workers=2,steps=8),tmp_path)
    out=vm.generate(task,{},Job(),stats(),q["chars"])
    assert out[0]==out[2] and out[1]!=out[0] and all(valid(p) for p in out)
    assert plan(r,config(workers=5,steps=8),tmp_path)[1]["requests"]==0

def test_edge_failure_next_and_resume(tmp_path,monkeypatch):
    class Fake:
        retries=0
        def __init__(self,job): pass
        def speak(self,text,opts,p):
            if text=="B":
                raise multi.EdgeError("No audio",isolated=True)
            sf.write(p,np.ones(2400)*.01,24000)
    monkeypatch.setattr(vm,"Edge",Fake)
    task,q=plan(rows("A","B","C"),config("Edge TTS"),tmp_path)
    with pytest.raises(ValueError,match="còn 1"):
        vm.generate(task,{},Job(),stats(),q["chars"])
    assert valid(task[0][0]) and not valid(task[1][0]) and valid(task[2][0])
    assert plan(rows("A","B","C"),config("Edge TTS"),tmp_path)[1]["requests"]==1

def test_parallel_cancel_no_new_write(tmp_path):
    task,q=plan(rows("Xin chào", "Tạm biệt"),config(),tmp_path)
    j=Job();j.cancel()
    with pytest.raises(Cancelled): vm.generate(task,{},j,stats(),q["chars"])
    assert not list(tmp_path.glob("*.wav"))

def test_voice_gui(tmp_path):
    from app.main_window import Window,QApplication
    app=QApplication.instance() or QApplication([])
    w=Window()
    cfg=w.studio.cfg()
    cfg.update(backend="VieNeu-TTS",nano_steps=8,nano_workers=5)
    w.studio.restore(cfg)
    assert w.studio.cfg()["nano_steps"]==8 and "nano_workers" not in w.studio.cfg()
    assert w.options.allow(dict(backend="Edge TTS"))
    w.workspace.flush=lambda *_: True
    w.close()
