from contextlib import nullcontext
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from core import cleaning302 as c, precision, subtitle_detector as scan
from core.subtitle_processor import cue


def test_resume_after_filter(tmp_path,monkeypatch):
    job=SimpleNamespace(check=lambda:None,report=Mock())
    monkeypatch.setattr("core.performance18.guard",lambda *_:None)
    monkeypatch.setattr("core.performance18.boundary",lambda:None)
    engine=Mock(incomplete=False)
    monkeypatch.setattr(scan,"OCR",lambda _:engine)
    texts=["I love3 you","I love you","https://example.org","Xin chào các bạn."]
    screen=SimpleNamespace(engine=engine,read=lambda img,t:(texts[img],.7,None),hits=0)
    monkeypatch.setattr(scan,"Screen",lambda *_:screen)
    frames=Mock(return_value=nullcontext(range(4)))
    monkeypatch.setattr(scan,"stream",frames)
    def stop(rows,*args):
        assert [(r["start"],r["end"]) for r in rows]==[(0,2),(3,4)]
        assert rows[0]["text"]=="I love you"
        raise InterruptedError
    monkeypatch.setattr(scan,"verify",stop)
    def run():
        first=c.frame_filter(c.snapshot314(),precision.DEEP,True,True,job,tmp_path)
        return scan.scan(dict(duration=4,key="sample"),(0,0,1,1),precision.DEEP,1,.8,
                         job,True,tmp_path,keep_raw=True,filter_noise=True,
                         safe_clean=True,before_frames=first)
    with pytest.raises(InterruptedError):
        run()
    assert [r["text"] for r in json.loads(next(tmp_path.glob("ocr-*.json")).read_text())["raw"]]==texts
    monkeypatch.setattr(scan,"verify",lambda rows,*_:rows)
    result,raw=run()
    assert [r["text"] for r in raw]==texts
    assert len(result)==2 and frames.call_count==1
    assert json.loads((tmp_path/"Cleaning"/"ocr-report.json").read_text())["total"]==4


def test_partial_preserved_and_scheduled(monkeypatch):
    row=dict(cue(0,1,"K"),incomplete=True)
    kept=c.frame_filter(c.snapshot314(),precision.DEEP,True,True,Mock(),None)([row])
    assert kept==[row]
    monkeypatch.setattr(precision,"uncertain",lambda *_:False)
    monkeypatch.setattr(precision,"stream",lambda *a,**kw:nullcontext(range(10)))
    engine=Mock(incomplete=True)
    engine.read.return_value=("K",.8,None)
    precision.verify(kept,dict(duration=1),(),engine,.8,Mock())
    assert engine.read.call_count==3


def test_legacy_and_controls():
    cfg=c.snapshot314()
    old=cfg.copy()
    old.pop("preverify316")
    assert c.frame_filter(old,precision.DEEP,True,True,Mock(),None) is None
    assert c.frame_filter(cfg,"Việt",True,True,Mock(),None) is None
    rows=[cue(0,1,"I love3 you"),cue(1,2,"I love you"),cue(2,3,"https://example.org")]
    assert len(c.frame_filter(cfg,precision.DEEP,False,False,Mock(),None)(rows))==3
    decisions=[]
    kept=c.frame_filter(cfg,precision.DEEP,True,True,Mock(),None,decisions)(rows)
    assert len(kept)==1 and kept==c.result(decisions)
    assert [r for d in decisions for r in d["group"]]==rows


def test_english_no_vietnamese_rules():
    rows=[cue(0,1,"Welcome to the show."),cue(1,2,"https://example.org")]
    assert c.frame_filter(c.snapshot314(),precision.EN_DEEP,True,True,Mock(),None)(rows)==rows[:1]
    assert c.frame_filter(c.snapshot314("safe"),precision.EN_DEEP,True,True,Mock(),None)(rows)==rows
