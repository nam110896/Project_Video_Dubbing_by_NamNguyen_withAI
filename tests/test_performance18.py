import os,time
import pytest
from core import performance18 as p
from core.video_reader import Job,Cancelled
from tts import voice_manager as vm
from tts.tts_cache import valid,plan
import soundfile as sf
import numpy as np


def test_machines():
    machine=p.profile(8489295872,1762361344,4,"Auto Optimize",2)
    assert machine["mode"]=="Low Memory" and machine["workers"]==1
    assert p.profile(16*p.G,12*p.G,8,"Auto Optimize",2)["workers"]==3
    assert p.profile(32*p.G,24*p.G,24,"Auto Optimize",2)["workers"]==8
    assert p.profile(32*p.G,24*p.G,24,"Custom",3)["workers"]==3
    assert p.profile(None,None,None,"Auto Optimize",2)["workers"]==1


def test_guard(monkeypatch):
    monkeypatch.setattr(p,"release",lambda:None)
    monkeypatch.setattr(time,"sleep",lambda _:None)
    values=iter([0,0,2*p.G])
    monkeypatch.setattr(p,"memory",lambda:(8*p.G,next(values)))
    events=[]
    p.guard(Job(lambda *a:events.append(a)),.4)
    assert len(events)==1
    monkeypatch.setattr(p,"memory",lambda:(8*p.G,0))
    j=Job()
    j.cancel()
    with pytest.raises(Cancelled):
        p.guard(j,0)


@pytest.mark.parametrize("kind",p.LOCAL)
def test_resume_local(tmp_path,monkeypatch,kind):
    monkeypatch.setattr(p,"FILE",tmp_path/"device")
    monkeypatch.setattr(p,"memory",lambda:(8*p.G,1600*1024**2))
    monkeypatch.setattr(p,"release",lambda:None)
    calls=[]
    class Engine:
        def __init__(self,threads=1): pass
        def speak(self,text,opts,path):
            calls.append(text)
            sf.write(path,np.zeros(500),24000)
    monkeypatch.setattr(vm,"Nano",Engine)
    monkeypatch.setattr(vm,"Local",Engine)
    rows=[dict(speaker="A",text=f"Câu số {i}") for i in range(50)]
    cfg=dict(backend=kind,voices={"A":"Test"},rate=1,pitch=0,price=0,dict="",nano_steps=16,nano_workers=10)
    tasks,q=plan(rows,cfg,tmp_path)
    stats=dict(cached=0,generated=0,failed=0)
    j=Job()
    j.report=lambda f,msg:j.cancel() if f>=.4 else None
    with pytest.raises(Cancelled):
        vm.generate(tasks,{},j,stats,q["chars"])
    assert j.tts_slots==1
    existing=[t for t in tasks if valid(t[0])]
    assert 20<=len(existing)<50
    calls.clear()
    p.save("Custom",2)
    monkeypatch.setattr(p,"memory",lambda:(32*p.G,20*p.G))
    monkeypatch.setattr(os,"cpu_count",lambda:16)
    tasks,q=plan(rows,dict(cfg,nano_workers=1),tmp_path)
    j=Job()
    paths=vm.generate(tasks,{},j,stats,q["chars"])
    assert len(calls)==50-len(existing)
    assert all(map(valid,paths)) and j.tts_slots==2


def test_preferences(tmp_path,monkeypatch):
    monkeypatch.setattr(p,"FILE",tmp_path/"local")
    assert p.load()[0]=="Auto Optimize"
    p.save("Custom",3)
    assert p.load()==("Custom",3)
    p.FILE.write_text("{")
    assert p.load()[0]=="Auto Optimize"


def test_property_ui(tmp_path,monkeypatch):
    from app.main_window import QApplication,Window
    monkeypatch.setattr(p,"FILE",tmp_path/"profile")
    monkeypatch.setattr(p,"memory",lambda:(8*p.G,1600*1024**2))
    a=QApplication.instance() or QApplication([])
    w=Window()
    t=w.properties
    assert "Low Memory" in t.policy_label.text()
    w.studio.nano_mode.setCurrentIndex(0)
    before=w.studio.cfg()
    t.mode.setCurrentText("Custom")
    t.limit.setValue(1)
    t.apply_mode()
    assert p.load()==("Custom",1)
    assert w.studio.cfg()==before
    assert "nano_workers" not in before
    assert "Piper" not in before["worker_counts"]
    w.studio.restore(dict(before,nano_workers=9))
    assert w.studio.cfg()["nano_steps"]==16
    t.reset_mode()
    assert p.load()[0]=="Auto Optimize"
    w.workspace.flush=lambda *_:True
    w.close()
