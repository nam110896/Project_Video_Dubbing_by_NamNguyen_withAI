import os
from core import performance18 as perf
from app.main_window import Window,QApplication

def test_modes_and_settings(tmp_path,monkeypatch):
    monkeypatch.setattr(perf,"FILE",tmp_path/"local.json")
    monkeypatch.setattr(perf,"memory",lambda:(16*perf.G,8*perf.G))
    monkeypatch.setattr(os,"cpu_count",lambda:8)
    app=QApplication.instance() or QApplication([])
    w=Window()
    t,s,o=w.properties,w.studio,w.options
    assert t.preview.columnCount()==6
    assert t.preview.item(0,3).text()=="3"
    assert t.preview.item(4,3).text()=="1"
    t.mode.setCurrentText("Custom")
    t.limit.setValue(1)
    assert t.preview.item(0,5).text()=="1"
    assert perf.load()[0]=="Auto Optimize"
    assert not perf.FILE.exists()
    assert s.workers.value()==3 and o.worker_control.value()==3
    t.apply_mode()
    assert s.workers.value()==1 and o.worker_control.value()==1
    assert not o.worker_control.isEnabled()
    s.backend.setCurrentText("Edge TTS")
    assert o.worker_control.isEnabled()
    o.worker_control.setValue(5)
    assert s.worker_counts["Edge TTS"]==5
    assert t.data()["estimated_workers_by_engine"]["Edge TTS"]==1
    t.reset_mode()
    assert t.data()["estimated_workers_by_engine"]["Edge TTS"]==3
    assert s.worker_counts["Edge TTS"]==5
    s.backend.setCurrentText("Piper")
    assert o.worker_control.value()==3 and not o.worker_control.isEnabled()
    w.workspace.flush=lambda *_:True
    w.close()
