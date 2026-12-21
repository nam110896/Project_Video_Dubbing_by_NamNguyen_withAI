from pathlib import Path
import ctypes, json, unicodedata
from contextlib import nullcontext
import pytest
from app.main_window import Window,QApplication,Worker
from app import book_tab
from core import book27 as b, narration as n, local_review as review, properties17 as props, separate, local229
from core.video_reader import Job,Cancelled
from core.subtitle_processor import cue
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QInputDialog,QTableWidget
from tts import pronunciation

@pytest.fixture
def window(tmp_path,monkeypatch):
    monkeypatch.setattr(book_tab,"DATA",tmp_path)
    QSettings("VietDubPro","Books27").clear()
    app=QApplication.instance() or QApplication([])
    w=Window()
    w.ask=lambda *_:True
    w.tabs.setCurrentIndex(w.book_index)
    yield w
    w.close()
    app.processEvents()

def test_project_edit(window,tmp_path,monkeypatch):
    page=window.book
    src=tmp_path/"SachA.txt"
    src.write_text("Xin chào.\n\nHello world.\n\nHẹn gặp lại.",encoding="utf8")
    monkeypatch.setattr(book_tab.QFileDialog,"getOpenFileName",lambda *a:(str(src),""))
    page.import_txt()
    page.segment()
    assert page.home.name=="SachA_read_project"
    assert (page.home/"transcript.txt").read_text().count("\n")==4
    assert page.independent.isHidden()
    page.table.selectAll()
    page.modify(True)
    assert len(page.rows())==1 and page.rows()[0]["lang"]=="auto"
    assert len(page.checked_rows())>=2
    page.undo_table()
    page.table.selectRow(1)
    page.modify(False)
    assert len(page.rows())==2
    page.undo_table()
    assert len(page.rows())==3
    page.new()
    page.source.setPlainText("Một câu mới.")
    page.autosave()
    assert page.home.name=="user_read_project"
    assert "Hello" in src.read_text()

def test_preview_changes(window,monkeypatch):
    page=window.book
    text="Trang 3\nTrang 4\nTôi có 30%."
    page.source.setPlainText(text)
    monkeypatch.setattr(book_tab.QDialog,"exec",lambda _:False)
    page.filter_text()
    assert page.source.toPlainText()==text
    def select(d):
        t=d.findChild(QTableWidget)
        t.item(0,0).setCheckState(Qt.Unchecked)
        t.item(2,3).setText("Tôi có ba mươi phần trăm.")
        return True
    monkeypatch.setattr(book_tab.QDialog,"exec",select)
    page.filter_text()
    assert page.source.toPlainText()=="Trang 3\nTôi có ba mươi phần trăm."
    page.undo_clean()
    assert page.source.toPlainText()==text

def test_limits():
    rows=[dict(text="từ "*7,pause="chunk"),dict(text="từ "*8,pause="sentence"),dict(text="từ",pause="paragraph")]
    assert len(b.edit_rows(rows,[0,1],True)[0]["text"].split())==15
    for ids in ([0,1,2],[0,2],[1],[]):
        with pytest.raises(ValueError):b.edit_rows(rows,ids,True)
    assert b.edit_rows(rows,[2,0],False)==[rows[1]]

def test_audio_project(tmp_path,monkeypatch):
    import numpy as np, soundfile as sf
    folder=b.create(tmp_path,"SachA")
    cfg=b.clean_options(dict(backend="Piper",voice="vi_VN-vais1000-medium"))
    rows=b.split_text("Xin chào.")
    b.save(folder,"SachA","Xin chào.",rows,b.source_key("Xin chào."),cfg)
    tasks,_=b.cached_tasks(folder,rows,cfg)
    sf.write(str(tasks[0][0]),np.sin(np.arange(24000)*.04)*.2,24000)
    result=b.synthesize(folder,"SachA",rows,cfg,{},Job(),{},True)
    assert result==folder/"SachA_read.mp3" and result.stat().st_size>1000
    assert json.loads((folder/"progress.json").read_text())["status"]=="complete"
    other=folder/"Voices"/"original.wav"
    other.write_bytes(b"private")
    marker=folder/"Runs"/"test.json"
    b.save_run(marker,status="stopped")
    assert not b.cleanable(folder)
    marker.unlink()
    assert b.cleanable(folder)==[tasks[0][0]]
    assert other.exists()

def test_qwen_resume(tmp_path,monkeypatch):
    monkeypatch.setattr(review,"CACHE",tmp_path)
    monkeypatch.setattr(review.builtin,"engine",lambda *args:nullcontext())
    job=Job()
    job.retry_limit=3
    job.review_batch=50
    monkeypatch.setattr(job.retry_now,"wait",lambda _:True)
    calls=[]
    def infer(model,data,job):
        keys=list(data["duyet"])
        calls.append((keys[0],len(keys)))
        if 2<=len(calls)<=4:raise ValueError("Qwen3 bị ngắt trong khi xử lý.")
        return {k:v[1] for k,v in data["duyet"].items()}
    monkeypatch.setattr(review,"infer",infer)
    rows=[cue(i,i+.5,"Câu số "+str(i)) for i in range(103)]
    out=review.review(rows,[],review.builtin.NAME,job)
    assert len(out)==103 and calls[:5]==[("1",50),("51",50),("51",25),("51",10),("51",5)]
    assert [pair[0][0]["text"] for pair in out]==[r["text"] for r in rows]

def test_countdown(monkeypatch):
    events=[]
    j=Job(lambda _,msg:events.append(msg))
    j.retry_limit=1
    monkeypatch.setattr(j.retry_now,"wait",lambda _:False)
    assert not j.wait_retry(ValueError("Thiếu mô hình"),0,"test")
    assert j.wait_retry(ctypes.ArgumentError("expected LP_Counters"),.5,"test")
    assert len(events)==21 and "20s" in events[0] and "1s" in events[-2]
    assert not j.wait_retry(TimeoutError(),0,"test")
    j.cancel()
    with pytest.raises(Cancelled):j.wait_retry(MemoryError(),0,"test")

def test_props(monkeypatch):
    def broken():raise ctypes.ArgumentError("expected LP_Counters")
    monkeypatch.setattr(props,"_process_reader",broken)
    monkeypatch.setattr(props,"_system_reader",lambda:lambda x:0)
    assert props._windows_ram()==(None,None,None)

def test_missing_mdx(window,tmp_path,monkeypatch):
    monkeypatch.setattr(separate,"MODEL",tmp_path/"missing.onnx")
    for choice in [3,2,1,0]:
        window.output.mp4_mode.setCurrentIndex(0)
        window.mixer.mode.setCurrentIndex(4)
        monkeypatch.setattr(QInputDialog,"getItem",lambda *a:(a[3][choice],True))
        assert window.check_mix()==(choice in (0,1))
        if choice==1:assert window.mixer.mode.currentIndex()==3
        if choice==0:assert window.output.mp4_mode.currentIndex()==1
        if choice==2:assert window.tabs.currentIndex()==4

def test_track_guard(tmp_path):
    p=tmp_path/"test.mp3"
    original=[cue(1,2,"Chào bạn.")]
    meta=dict(text=n.signature(original),fingerprints=n.fingerprints(original),original=[[1000,2000]],fitted=[[900,2010]],pace=[1])
    side=p.with_suffix(".timing.json")
    side.write_text(json.dumps(meta))
    assert n.verify(p,[cue(1.002,2,unicodedata.normalize("NFD","Chào  bạn."))])
    assert n.verify(p,[cue(.9,2.01,"Chào bạn.")])
    assert n.verify(p,[dict(original[0],start=.8,end=2.1,anchor=[1,2],pace=1.15)])
    for r in [cue(1,2,"Khác."),cue(1.01,2,"Chào bạn."),dict(original[0],speaker="B")]:
        with pytest.raises(ValueError,match="Dòng 1"):n.verify(p,[r])
    del meta["fingerprints"]
    side.write_text(json.dumps(meta))
    assert n.verify(p,original)

def test_worker_retries(monkeypatch):
    attempts=[]
    def task(job):
        attempts.append(1)
        if len(attempts)==1:raise TimeoutError()
        return 42
    w=Worker(task)
    w.restartable=True
    w.job.allow_retry=True
    w.job.retry_limit=1
    monkeypatch.setattr(w.job.retry_now,"wait",lambda _:True)
    w.run()
    assert w.result==42 and len(attempts)==2

def test_draft(window):
    page=window.book
    page.source.setPlainText("Xin chào.")
    page.segment()
    page.source.setPlainText("Một văn bản mới.")
    page.segment()
    page.restore_source()
    assert page.source.toPlainText()=="Xin chào."
    assert page.checked_rows()[0]["text"]=="Xin chào."

def test_portable_cache(tmp_path):
    from core import portable16 as pack
    (tmp_path/pack.MANIFEST).write_text("{}")
    state=tmp_path/pack.STATE
    state.mkdir()
    voices=tmp_path/pack.VOICES
    voices.mkdir()
    cache=voices/("a"*64+".wav")
    cache.touch()
    (voices/"input.wav").touch()
    assert set(local229.portable_cache(tmp_path))=={cache}
    (state/"voice_pending.json").touch()
    assert not local229.portable_cache(tmp_path)

def test_english_mode(tmp_path,monkeypatch):
    monkeypatch.setattr(pronunciation,"ROOT",tmp_path/"dict")
    pronunciation.save("Welcome = queo com",pronunciation.read())
    cfg=b.clean_options(dict(native_en=True))
    rows=[dict(text="Welcome",lang="en",pause="paragraph")]
    assert pronunciation.spoken_rows(rows,cfg)==rows
    assert b.cached_tasks(tmp_path,rows,cfg)[0][0][1]=="Welcome"
    assert pronunciation.spoken_rows(rows,dict(cfg,native_en=False))[0]["lang"]=="vi"
