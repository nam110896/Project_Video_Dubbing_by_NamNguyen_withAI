"""Offscreen UI contracts for numbering, search, settings and project persistence."""
from pathlib import Path
from unittest.mock import Mock
import pytest
from PySide6.QtWidgets import QApplication, QPushButton
from PySide6.QtCore import Qt
from app.main_window import Window
from app.editor35 import Replace, sort_view
from core.subtitle_processor import cue
from core.subtitle_manager import read_srt, srt
from core.transcript33 import save_rows, load_rows


@pytest.fixture(scope="module")
def window():
    app=QApplication.instance() or QApplication([])
    w=Window()
    w.editor.jump=lambda *args:None
    w.workspace.flush=Mock(return_value=True)
    w.ask=lambda *_:True
    yield w
    w.deleteLater()
    app.processEvents()


@pytest.fixture
def editor(window):
    e=window.editor
    e.find.clear()
    e.limit35.setCurrentIndex(0)
    sort_view(e,None)
    rows=[dict(cue(i,i+1,t,c),id=n) for i,(n,t,c) in enumerate([
        (7,"abc abc",.8),(16,"abc",.2),(642,"Stop",.98)])]
    e.fill(rows)
    return e


def test_numbers_and_undo(editor,tmp_path):
    e=editor
    before=e.rows()
    assert e.total317.text()=="3 / 3"
    assert [e.table.item(i,0).text() for i in range(3)]==["1","2","3"]
    assert [r["id"] for r in before]==[7,16,642]
    sort_view(e,4)
    e.find.setText("abc")
    assert e.total317.text()=="2 / 3"
    e.find.clear()
    assert e.rows()==before
    e.remove_rows(before,[1],"test")
    assert e.table.item(1,0).text()=="2" and e.rows()[1]["id"]==642
    e.undo_review()
    assert e.rows()==before
    sort_view(e,None)
    e.table.setCurrentCell(0,3)
    e.modify("merge")
    merged=e.rows()
    assert [r["id"] for r in merged]==[7,642]
    assert merged[0]["source_ids"]==[7,16]
    project={"video":{"path":"sample.mp4"}}
    project.update(save_rows(tmp_path,project,merged))
    assert load_rows(tmp_path,project)==merged
    e.undo_review()
    assert e.rows()==before
    srt(tmp_path/"out.srt",before,sequential=True)
    saved=read_srt(tmp_path/"out.srt")
    assert [r["id"] for r in saved]==[1,2,3]
    assert [r["id"] for r in e.rows()]==[7,16,642]


def test_replace_occurrence(editor):
    d=Replace(editor)
    d.key.setText("abc")
    d.next()
    d.next()
    assert d.cursor317==1
    assert editor.rows()[0]["text"]=="abc abc"
    d.value.setText("abcd")
    assert d.cursor317==1
    d.one()
    assert editor.rows()[0]["text"]=="abc abcd"
    assert d.hits[d.cursor317][0]==1
    d.one()
    assert editor.rows()[1]["text"]=="abcd"
    assert not d.single.isEnabled()
    d.undo()
    assert editor.rows()[0]["text"]=="abc abc"
    d.close()


def test_batch_replace(editor):
    d=Replace(editor)
    d.key.setText("abc")
    d.preview()
    d.t.item(1,0).setCheckState(Qt.Unchecked)
    d.value.setText("xyz")
    d.apply()
    assert [r["text"] for r in editor.rows()]==["xyz xyz","abc","Stop"]
    assert [r["id"] for r in editor.rows()]==[7,16,642]
    d.close()


def test_controls(window):
    w=window
    def buttons(tab):
        return {b.text() for b in tab.findChildren(QPushButton)}
    assert not buttons(w.editor) & {"Lọc link và chữ rác","Cập nhật lời thoại không ID","MP4 • Giọng AI nâng cao"}
    assert {"Lọc chính xác","Lọc tích cực","Thanh lọc","Tạo thẳng MP4"} <= buttons(w.editor)
    assert not buttons(w.ocr) & {"Dò model","Send to Editor"}
    assert not w.ocr.isAncestorOf(w.deep_model)
    assert w.audition.isAncestorOf(w.book.english) and w.audition.isAncestorOf(w.book.native)
    assert "Tải và cài giọng Anh" in buttons(w.audition)
    assert not w.studio.isAncestorOf(w.book.english)


def test_review_group_suggestion_and_restore(editor,tmp_path,monkeypatch):
    from test_similarity317 import screenshot_rows
    from app.review33 import Details
    from core import cleaning302 as c
    e=editor
    e.fill(screenshot_rows())
    original=e.rows()
    cfg=c.snapshot314(root=tmp_path/"rules")
    ds=c.analyze(original,cfg)
    d=Details(e,original,[(x["group"],x["best"]) for x in ds],ds,cfg)
    d.filter302.setCurrentIndex(6)
    assert d.table.rowCount()==1 and not d.table.isRowHidden(0)
    assert d.table.item(0,1).text()=="1, 2, 3, 4, 5"
    d.table.selectRow(0)
    d.use_suggestion()
    assert "biết ai sẽ" in d.table.item(0,6).text()
    assert e.rows()==original
    monkeypatch.setattr(e.m,"require",lambda:dict(duration=1200))
    monkeypatch.setattr(e.m.workspace,"home",tmp_path)
    monkeypatch.setattr(c,"learned",lambda *_:None)
    (tmp_path/"project.json").write_text('{"transcript":"saved.txt"}')
    d.finish()
    assert len(e.rows())==1 and "Ngươi và ta" in e.rows()[0]["text"]
    assert e.rows()[0]["source_ids"]==[486,488,489,491,492]
    e.undo_review()
    assert e.rows()==original
    d.close()
