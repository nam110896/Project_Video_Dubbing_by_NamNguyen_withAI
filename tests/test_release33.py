import json
import pytest
from PySide6.QtCore import Qt, QItemSelectionModel
from app import workspace, subtitle_ocr_tab
from app.main_window import QApplication
from app.review33 import Details, Advanced
from core.precision import DEEP
from core.subtitle_processor import cue
from core.transcript33 import load_rows,save_rows
from core.subtitle_manager import read_txt
from test_process15 import open_film,wait

@pytest.fixture
def film(tmp_path,clip,monkeypatch):
    monkeypatch.setattr(workspace,"DATA",tmp_path/"app")
    app=QApplication.instance() or QApplication([])
    w=open_film(app,clip,tmp_path)
    yield app,w
    w.close()

def select(d,*nums):
    sm=d.table.selectionModel()
    for n in nums:
        sm.select(d.table.model().index(n,0),QItemSelectionModel.Select|QItemSelectionModel.Rows)

def test_scan(film,monkeypatch):
    app,w=film
    assert w.ocr.engine.currentText()==DEEP==w.options.ocr_engine.currentText()
    w.importer.set_roi((0,0,1,1),False)
    assert w.importer.selected_roi()==(0,.75,1,1)
    w.importer.set_roi((0,.55,1,.95))
    assert w.importer.selected_roi()==(0,.55,1,.95)
    def scan(*args,**kwargs):
        rows=[cue(1,2,"Xin chào các bạn"),cue(2,3,"Xin chào các bạn")]
        return rows,rows
    monkeypatch.setattr(subtitle_ocr_tab,"scan",scan)
    w.ocr.go(False)
    wait(app,w)
    assert not w.errors
    rows=w.editor.rows()
    assert len(rows)==1 and rows[0]["start"]==1
    assert len(w.editor.snapshot)==2
    assert read_txt(w.workspace.home/"Thử video_transcript.txt")[0]["text"]==rows[0]["text"]
    assert not (w.workspace.home/"transcript.json").exists()

def test_yellow(film):
    app,w=film
    w.editor.fill([cue(0,1,"Một",.25),cue(1,2,"Hai",.35),cue(2,3,"Ba",.2,approved=True),cue(3,4,"Bốn",.4),cue(4,5,"Năm",.3)])
    old=w.editor.rows()
    d=Details(w.editor,old)
    assert d.table.rowCount()==4
    select(d,0,1)
    d.change("merge")
    select(d,1,2)
    d.change("delete")
    assert w.editor.rows()==old
    d.finish()
    assert d.result()
    rows=w.editor.rows()
    assert [r["text"] for r in rows]==["Một Hai","Ba"]
    assert rows[0]["start"]==0 and rows[0]["end"]==2
    home=w.workspace.home
    assert load_rows(home,json.loads((home/"project.json").read_text()))==rows
    w.editor.undo_review()
    assert w.editor.rows()==old

def test_preview(film):
    _,w=film
    w.editor.fill([cue(0,1,"Xin chào"),cue(1,2,"Bạn khỏe"),cue(2,3,"Không sao")])
    rows=w.editor.rows()
    d=Details(w.editor,rows,[([r],r) for r in rows])
    assert d.table.rowCount()==3
    select(d,0,1)
    d.change("delete")
    d.table.item(0,0).setCheckState(Qt.Unchecked)
    d.table.item(2,6).setText("Hẹn gặp lại")
    d.finish()
    assert [r["text"] for r in w.editor.rows()]==["Xin chào","Hẹn gặp lại"]

def test_advanced(film,monkeypatch):
    _,w=film
    d=Advanced(w.editor)
    d.numbers["rate"].setValue(.5)
    d.apply()
    assert not d.result()
    d.reject()
    assert w.studio.rate.value()!=.5
    calls=[]
    monkeypatch.setattr(w,"generate",lambda *a,**k:calls.append(k))
    def use(d):
        d.numbers["rate"].setValue(1.1)
        d.overlap.setChecked(False)
        d.apply()
        return d.result()
    monkeypatch.setattr(Advanced,"exec",use)
    w.editor.advanced_mp4()
    assert calls==[dict(direct_mp4=True)]
    assert w.studio.cfg()["rate"]==1.1 and not w.studio.cfg()["overlap"]

def test_old(tmp_path):
    r=dict(cue(0,1,"Trời đẹp",.45),id=12,anchor=[0,1],pace=1.15,original="Trời đep")
    p={"video":{"path":"phimA.mp4"},"transcript":"transcript.json"}
    old=tmp_path/"transcript.json"
    old.write_text(json.dumps(dict(rows=[r])))
    p.update(save_rows(tmp_path,p,load_rows(tmp_path,p)))
    assert old.exists() and load_rows(tmp_path,p)==[r]
    path=tmp_path/"phimA_transcript.txt"
    path.write_text(path.read_text().replace("Trời đẹp","Trời mưa"))
    assert load_rows(tmp_path,p)[0]["confidence"]==0

def test_real_multiframe(film):
    app,w=film
    w.ocr.go(False)
    wait(app,w)
    assert not w.errors,w.errors
    assert w.editor.rows()
    assert (w.workspace.home/"Thử video_transcript.txt").is_file()

def test_advanced_export(film,tmp_path,monkeypatch):
    app,w=film
    w.studio.backend.setCurrentText("Piper")
    w.editor.fill([cue(1,4,"Xin chào Việt Nam.")])
    w.output.mp4_mode.setCurrentIndex(1)
    def apply(d):
        d.numbers["rate"].setValue(1.05)
        d.apply()
        return d.result()
    monkeypatch.setattr(Advanced,"exec",apply)
    w.editor.advanced_mp4()
    wait(app,w)
    assert not w.errors,w.errors
    assert (tmp_path/"Phim"/"Phim_VI.mp4").is_file()
    assert w.studio.cfg()["rate"]==1.05

def test_dialog_routing(film,monkeypatch):
    _,w=film
    w.editor.fill([cue(1,2,"Xin chào",.2),cue(3,4,"Chào bạn",.9)])
    rows=w.editor.rows()
    visited=[]
    def inspect(d):
        visited.append((d.yellow,d.table.rowCount()))
        select(d,0)
        d.change("delete")
        d.reject()
        return 0
    monkeypatch.setattr(Details,"exec",inspect)
    w.editor.suggest(rows,[([r],r) for r in rows],"Thanh lọc")
    w.editor.yellow_review()
    assert visited==[(False,2),(True,1)]
    assert w.editor.rows()==rows

def test_different_speakers(film):
    _,w=film
    w.editor.fill([cue(1,2,"Xin chào",.2),cue(3,4,"Chào bạn",.3,"B")])
    d=Details(w.editor,w.editor.rows())
    select(d,0,1)
    d.change("merge")
    assert len(d.work)==2 and "cùng vai" in d.note.text()
    d.change("approve")
    d.finish()
    assert all(r["status"]=="approved" for r in w.editor.rows())
