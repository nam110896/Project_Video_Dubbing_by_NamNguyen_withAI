import numpy as np
import cv2
import pytest
from PIL import Image, ImageDraw, ImageFont
from core.ocr_engine import OCR
from core.precision import DEEP
from core.multiline34 import layout
from core.subtitle_processor import cue
from core.finishing import filter_dialogue
from core import precision

@pytest.fixture(scope="module")
def reader():
    return OCR(DEEP)

def picture(lines):
    im=Image.new("RGB",(960,250),"#272c34")
    draw=ImageDraw.Draw(im)
    font=ImageFont.truetype("DejaVuSans-Bold.ttf",34)
    for i,t in enumerate(lines):
        draw.text((480,35+i*57),t,fill="white",anchor="mt",font=font)
    return np.array(im)[:,:,::-1].copy()

@pytest.mark.parametrize("n",[1,2,3])
def test_lines(reader,n):
    lines=["Xin chào Việt Nam","Chúc bạn một ngày vui","Hẹn gặp lại bạn"][:n]
    t,c,_=reader.read(picture(lines),(0,0,1,1))
    print(n,t,c)
    assert t.casefold()==" ".join(lines).casefold()

@pytest.mark.parametrize("k",[0,1])
def test_lost(k):
    a=[(30,5,400,35),(20,30,440,65)]
    assert len(layout(np.zeros((70,450,3),np.uint8),a,{a[k]:None}))==2

def test_cleanup():
    a="Xin chào tất cả các bạn hôm nay"
    b="Chào em "+a
    result=[x["text"] for _,x in filter_dialogue([cue(1,2,b,.78),cue(2,3,a,.99)]) if x]
    assert b in result

def test_missing(reader,monkeypatch):
    part=picture(["Xin chào Việt Nam","Hẹn gặp lại bạn"])
    monkeypatch.setattr(reader,"boxes",lambda p:[(10,20,950,77),(10,79,950,142)])
    monkeypatch.setattr("core.viet_read.outlined",lambda *a:[])
    monkeypatch.setattr(reader.detail,"line",lambda p,b:("Xin chào Việt Nam",.98) if b[1]<50 else ("",0))
    monkeypatch.setattr("core.adaptive.flexible",lambda *a:("",0))
    monkeypatch.setattr(precision,"refine",lambda *a:a[4])
    for engine in (reader.detail,reader,reader.vietnamese):
        monkeypatch.setattr(engine,"recognize",lambda a:("",0))
    assert reader.lines(part,.8)[1]<.8 and reader.incomplete

def test_change_one_line(reader,monkeypatch):
    monkeypatch.setattr(reader,"boxes",lambda p:[(10,20,950,77),(10,79,950,142)])
    monkeypatch.setattr("core.viet_read.outlined",lambda *a:[])
    calls=[]
    def line(p,b):
        calls.append(b[1])
        return ("Xin chào" if b[1]==20 else "Bạn khỏe không",.99)
    monkeypatch.setattr(reader.detail,"line",line)
    monkeypatch.setattr(precision,"refine",lambda *a:a[4])
    reader.line_cache={}
    for t in ["Hẹn gặp lại bạn","Bạn khỏe không"]:
        reader.lines(picture(["Xin chào",t]),.8)
    assert calls==[20,79,79]

@pytest.mark.parametrize("lost",[True,False])
def test_vote(monkeypatch,lost):
    from types import SimpleNamespace
    from contextlib import nullcontext
    from core.video_reader import Job
    full="Xin chào bạn hẹn gặp lại bạn"
    short="hẹn gặp lại bạn"
    base,alternative=(short,full) if lost else (full,short)
    monkeypatch.setattr(precision,"stream",lambda *a,**k:nullcontext(range(10)))
    engine=SimpleNamespace(detail=SimpleNamespace(),read=lambda *a:(alternative,.96,.4))
    got=precision.verify([dict(cue(0,1,base,.42),incomplete=lost)],{"duration":1},None,engine,.8,Job())
    assert got[0]["text"]==full and not got[0].get("incomplete")
