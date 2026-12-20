from tts.tts_cache import plan,valid
from tts.voice_manager import generate
from core.video_reader import Job
from app.main_window import Window,QApplication
from config.settings import VOICE
import pytest

def test_profile():
    a=QApplication.instance() or QApplication([])
    w=Window()
    s=w.studio
    for i,k in enumerate(s.worker_defaults):
        s.backend.setCurrentText(k)
        s.workers.setValue(i+5)
    d=w.workspace.snapshot()
    s.workers.setValue(1)
    w.workspace.apply(d)
    for i,k in enumerate(s.worker_defaults):
        s.backend.setCurrentText(k)
        if k in ("Piper","VieNeu-TTS"):
            assert not s.workers.isEnabled()
        else:
            assert s.workers.value()==i+5
    assert s.workers.minimum()==1 and s.workers.maximum()==10
    w.workspace.flush=lambda *_:True
    w.close()

@pytest.mark.parametrize('kind',['Edge TTS','Piper','Local API','Azure','Google','VieNeu-TTS'])
def test_limits(kind,tmp_path):
    cfg=dict(backend=kind,voices={'A':'test'},local_model='a',rate=1.,pitch=0,price=0,dict='')
    paths=[]
    for n in [0,10,30]:
        tasks,q=plan([dict(text='Xin chào',speaker='A')],dict(cfg,worker_counts={kind:n}),tmp_path)
        p,_,opts=tasks[0]
        assert next(v for k,v in opts.items() if k.endswith('workers'))==max(1,min(10,n))
        paths.append(p)
    assert len(set(paths))==1

def test_piper(tmp_path):
    cfg=dict(backend='Piper',voices={'A':VOICE},rate=1.,pitch=0,price=0,dict='',worker_counts={'Piper':2})
    rows=[dict(speaker='A',text=x) for x in ('Xin chào.','Hẹn gặp lại.','Xin chào.')]
    tasks,q=plan(rows,cfg,tmp_path)
    stats=dict(generated=0,cached=0,failed=0)
    out=generate(tasks,{},Job(),stats,q['chars'])
    assert all(valid(p) for p in out) and out[0]==out[2]!=out[1]
    assert plan(rows,cfg,tmp_path)[1]['requests']==0
