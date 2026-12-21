import time, os
from pathlib import Path
import pytest
import soundfile as sf
import numpy as np
from app.main_window import Window,QApplication
from app import book_tab
from app.dictionary30 import Dictionary
from app.widgets import QFileDialog
from PySide6.QtCore import QSettings, Qt, QPoint,QPointF
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QSlider
from core import book27 as book,reader28 as rd,builtin_qwen as q
from core.video_reader import Job
from tts import pronunciation as pr, voice_manager as vm

@pytest.fixture(autouse=True)
def sandbox(tmp_path,monkeypatch):
    monkeypatch.setattr(pr,'ROOT',tmp_path/'Dictionary')
    monkeypatch.setattr(book_tab,'DATA',tmp_path)
    QSettings('VietDubPro','Books27').clear()

@pytest.fixture
def window():
    a=QApplication.instance() or QApplication([])
    w=Window();w.ask=lambda *_:True
    w.tabs.setCurrentIndex(w.book_index)
    w.show();a.processEvents()
    yield w
    w.close();a.processEvents()

def test_rules(monkeypatch,tmp_path):
    original=pr.read()
    pr.save('AI = ây ai\nAI Pro = pro\n(?i)Welcome = queo com\npro = khác',original)
    assert pr.prepare("AI Pro! ai AI WELCOME MAIL","")=="pro! ai ây ai queo com MAIL"
    assert pr.prepare("SDK","SDK=ét")=="ét"
    with pytest.raises(ValueError):pr.save("",original)
    for invalid in ["AI=a\nAI=b","=hello","a=","(?i)hi=a\nHi=b"]:
        with pytest.raises(ValueError):pr.parse(invalid)
    rows=[dict(text="Welcome, I love you!",lang="en",pause="paragraph")]
    cfg=book.clean_options({})
    spoken=pr.spoken_rows(rows,cfg)
    assert [r["lang"] for r in spoken]==["vi","en"]
    assert rows[0]["text"]=="Welcome, I love you!"
    before,_=book.cached_tasks(tmp_path,spoken,cfg)
    pr.save("Welcome = chào",pr.read())
    after,_=book.cached_tasks(tmp_path,spoken,cfg)
    assert before[0][0]!=after[0][0] and before[1][0]==after[1][0]
    assert "AI Pro" in (pr.ROOT/"pronunciation.bak").read_text()
    assert pr.pending("AI USD https://example.com")==["AI","USD"]
    monkeypatch.setattr(q,"ready",lambda:False)
    with pytest.raises(ValueError):pr.suggest(["AI"],Job())
    from contextlib import nullcontext
    monkeypatch.setattr(q,"ready",lambda:True)
    monkeypatch.setattr(q,"engine",lambda *a:nullcontext())
    monkeypatch.setattr(q,"infer",lambda *a:{"AI":"ây ai"})
    assert pr.suggest(["AI"],Job())=={"AI":"ây ai"} and pr.prepare("AI","")=="AI"

def test_table(window,tmp_path,monkeypatch):
    b=window.book
    assert b.independent.isHidden()
    b.shared.setChecked(False);assert b.independent.isHidden()
    b.shared.setChecked(True)
    original="Xin chào.\nTrang 3/4\nI love you.\nhttps://example.com"
    monkeypatch.setattr(book_tab.QDialog,"exec",lambda self:1)
    b.source.setPlainText(original);b.filter_text()
    assert "Trang" not in b.source.toPlainText() and "Trang" in b.audit.toPlainText()
    home=b.home
    b.new();b.open_project(home);b.undo_clean()
    assert b.source.toPlainText()==original
    b.segment()
    assert "Trang" in " ".join(x["text"] for x in b.rows())
    b.table.item(0,1).setText("Đã thay đổi")
    monkeypatch.setattr(QFileDialog,"getSaveFileName",lambda *a:(str(tmp_path/"out.txt"),""))
    b.export_txt()
    lines=(tmp_path/"out.txt").read_text().splitlines()
    assert len(lines)==1+b.table.rowCount()
    assert lines[1].startswith("1\tĐã thay đổi\t3\t")
    assert all(len(x.split("\t"))==6 for x in lines)

def test_dialog(window,monkeypatch,tmp_path):
    d=Dictionary(window,True)
    d.add("AI","ây ai")
    assert d.commit()
    d.add("AI","trùng");assert not d.commit()
    d.remove();d.add("ABC","a bê xê");assert d.commit()
    d.search.setText("abc");assert d.table.isRowHidden(0)
    d.restore();assert d.commit() and pr.prepare("ABC","")=="ABC"
    p=tmp_path/"export.txt"
    monkeypatch.setattr(QFileDialog,"getSaveFileName",lambda *a:(str(p),""))
    d.export_file()
    d.table.setRowCount(0)
    monkeypatch.setattr(QFileDialog,"getOpenFileName",lambda *a:(str(p),""))
    d.import_file();assert d.table.rowCount()==1
    window.book.source.setPlainText("USD");d.detect();d.proposed.setText("đô la Mỹ")
    d.approve();assert pr.prepare("USD","")=="đô la Mỹ"
    d.close()
    for flag in [1,0]:
        window.appearance.theme.setCurrentIndex(flag)
        window.appearance.language.setCurrentIndex(flag)
        d=Dictionary(window,False)
        assert d.table.rowCount()==2
        d.close()

def test_wheel(window):
    a=QApplication.instance()
    window.resize(1050,610)
    b=window.book
    b.shared.setChecked(False)
    scroll=window.tabs.widget(window.book_index).verticalScrollBar()
    slider=QSlider(b);slider.show()
    for w in (b.rate,b.format,slider,b.rate.lineEdit()):
        w.setFocus();a.processEvents()
        scroll.setValue(0)
        before=b.rate.value(),b.format.currentIndex(),slider.value()
        e=QWheelEvent(QPointF(4,4),QPointF(10,10),QPoint(),QPoint(0,-120),Qt.NoButton,Qt.NoModifier,Qt.NoScrollPhase,False)
        a.sendEvent(w,e)
        assert before==(b.rate.value(),b.format.currentIndex(),slider.value())
        assert scroll.value()>0

def wait(w):
    end=time.monotonic()+12
    while w.worker and time.monotonic()<end:
        QApplication.processEvents();time.sleep(.01)
    assert not w.worker

def test_missing_english_resume(window,monkeypatch):
    b=window.book
    b.shared.setChecked(False)
    b.backend.setCurrentText("Piper")
    b.format.setCurrentText("WAV")
    b.source.setPlainText("\n\n".join([f"Đây là câu thứ {i}." for i in range(7)]+["Hello world."]))
    b.segment()
    rows=b.checked_rows()
    assert len(rows)==8 and rows[-1]["lang"]=="en"
    tasks,_=book.cached_tasks(b.home,rows,b.book_settings())
    for p,_,_ in tasks[:7]:sf.write(str(p),np.ones(2400)*.2,24000)
    marker=book.run_path(b.home,rows,b.book_settings())
    book.save_run(marker,status="error",ready=7,total=8)
    b.update_status()
    assert not window.book_retry.isHidden() and not window.book_cancel.isHidden()
    window.ask=lambda *_:False
    b.start()
    assert not window.worker and marker.exists() and window.tabs.currentIndex()==3
    window.tabs.setCurrentIndex(window.book_index)
    window.ask=lambda *_:True
    calls=[]
    def fake(tasks,*args):
        for p,t,_ in tasks:
            if not book.valid(p):
                calls.append(t);sf.write(str(p),np.ones(2400)*.2,24000)
    monkeypatch.setattr(vm,"generate",fake)
    window.alert=calls.append
    window.book_retry.click();wait(window)
    assert calls==["Hello world."] and b.last_output.is_file()
    assert b.english.currentText()==pr.FALLBACK

def test_pause_cancel(window,monkeypatch):
    b=window.book
    b.source.setPlainText("Đây là một câu.")
    b.segment()
    def slow(tasks,secret,job,*args):
        while True:
            job.check();time.sleep(.01)
    monkeypatch.setattr(vm,"generate",slow)
    b.start()
    assert not window.stop.isHidden() and not window.book_cancel.isHidden()
    window.stop.click();wait(window)
    assert not window.book_retry.isHidden()
    window.book_retry.click()
    marker=window.worker.book_marker
    window.book_cancel.click();wait(window)
    assert not marker.exists() and window.book_retry.isHidden()
    assert b.source.toPlainText()=="Đây là một câu."

def test_unknown(tmp_path):
    p=tmp_path/"review.txt"
    cells=[["1","I love you.","3","Đoạn","EN"],["2","AI AI","2","Liền","EN"],["3","I love you.","3","Đoạn","EN"]]
    missing=pr.export_table(p,cells,"AI=ây ai\nlove=yêu")
    assert missing.read_text().splitlines()[1:]==["I = ","you = "]
    assert "Unknow • I, you" in p.read_text() and "ây ai ây ai" in p.read_text()
    assert pr.export_table(p,cells,"AI=ây ai\nI love you=ai lớp diu") is None

@pytest.mark.parametrize("fallback",[True,False])
def test_skipping_only_english(tmp_path,monkeypatch,fallback):
    cfg=book.clean_options(dict(backend="Piper",voice="vi",english=pr.FALLBACK if fallback else rd.ENGLISH[1],format="wav"))
    rows=pr.spoken_rows([dict(text=t,lang=l,pause="sentence") for t,l in [("Đọc trước","vi"),("unknown","en"),("Đọc sau","vi")]],cfg)
    def fake(tasks,*args):
        for path,t,_ in tasks:
            if t=="unknown":raise ValueError("bad pronunciation")
            sf.write(str(path),np.ones(2400)*.15,24000)
    monkeypatch.setattr(vm,"generate",fake)
    p=book.synthesize(tmp_path,"sample",rows,cfg,{},Job(),{})
    assert p.is_file() and "unknown" in Path(str(p)+".skipped.txt").read_text()
    assert book.read_run(tmp_path,rows,cfg)["skipped"]==[1]
    with pytest.raises(ValueError):
        book.synthesize(tmp_path,"sample",[dict(text="unknown",lang="vi",pause="chunk")],cfg,{},Job(),{})

def test_piper_real(tmp_path,monkeypatch):
    from config import settings
    import shutil
    folder=Path(os.getenv("DUB_EN_TEST","missing"))
    if not (folder/"en_US-lessac-medium.onnx").exists():pytest.skip("Requires English and Vietnamese Piper voices")
    shutil.copytree(folder,tmp_path/"English")
    monkeypatch.setattr(settings,"DATA",tmp_path)
    cfg=book.clean_options(dict(backend="Piper",voice=settings.VOICE,format="mp3"))
    rows,_=rd.split("Xin chào.\n\nHello world.\n\nTạm biệt.")
    p=book.synthesize(tmp_path,"sample",rows,cfg,{},Job(),dict(generated=0,cached=0,failed=0))
    assert p.stat().st_size>1024 and not book.read_run(tmp_path,rows,cfg)["skipped"]
    assert len(list((tmp_path/"Voices").glob("*.wav")))==3
