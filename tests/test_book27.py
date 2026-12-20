import shutil
import numpy as np
import soundfile as sf
import pytest
from core import book27 as book
from core.video_reader import Job, Cancelled
from tts import voice_manager as vm
from tts.tts_cache import valid

def options(**kw):
    return book.clean_options(dict(backend="Piper", voice="vi_VN-vais1000-medium", format="wav", **kw))

def stats():
    return dict(generated=0,cached=0,failed=0,retried=0,requests=0,charges=0)

def rows():
    return [dict(text=t,pause=p) for t,p in [("Một câu.","sentence"),("Hai câu.","paragraph"),("Ba câu.","chunk")]]

def test_split():
    source = 'Chào bạn! Tôi tên là Nam. ' + ' '.join(f'chữ{i}' for i in range(49)) + '\n\nĐây là đoạn mới, “rất vui!”'
    result=book.split_text(source)
    assert [w for r in result for w in book.words(r["text"])]==book.words(source)
    assert max(len(book.words(r["text"])) for r in result)==15
    assert sum(r["pause"]=="paragraph" for r in result)==2
    assert result[0]["pause"]=="sentence"
    book.validate_segments(result)
    with pytest.raises(ValueError): book.split_text(" \n\t")
    with pytest.raises(ValueError): book.validate_segments([dict(text="a "*16,pause="chunk")])

def test_portable(tmp_path):
    root=book.create(tmp_path,"Phim A")
    cfg=options()
    cfg["key"]="SECRET"
    book.save(root,"Phim A","Một câu.",rows(),book.source_key("Một câu."),cfg)
    other=tmp_path/"copied"
    shutil.copytree(root,other)
    d=book.load(other)
    assert d["rows"]==rows() and "key" not in d["settings"]
    assert d["source"]=="Một câu."
    assert not "SECRET" in (other/book.PROJECT).read_text()
    assert book.create(tmp_path,"Phim A")!=root

def test_resume_voice_and_export(tmp_path,monkeypatch):
    root=book.create(tmp_path,"Sách")
    cfg=options()
    rs=rows()
    calls=[]
    def generate(tasks,secret,job,s,allowed,retry):
        for p,t,o in tasks:
            if not valid(p):
                calls.append((o["voice"],t))
                sf.write(str(p),np.full(2400,.1*len(calls),dtype=np.float32),24000)
                if len(calls)==2: raise Cancelled()
        return [p for p,_,_ in tasks]
    monkeypatch.setattr(vm,"generate",generate)
    with pytest.raises(Cancelled): book.synthesize(root,"Sách",rs,cfg,{},Job(),stats())
    assert book.read_run(root,rs,cfg)["status"]=="stopped"
    assert book.read_run(root,rs,cfg)["ready"]==2
    # Move half-finished job to another directory before continuing.
    moved=tmp_path/"moved"
    shutil.copytree(root,moved)
    other=dict(cfg,voice="other")
    book.synthesize(moved,"Sách",rs,other,{},Job(),stats())
    assert len(calls)==5
    out=book.synthesize(moved,"Sách",rs,cfg,{},Job(),stats())
    assert len(calls)==6
    assert book.read_run(moved,rs,cfg)["status"]=="complete"
    samples,sr=sf.read(str(out))
    assert sr==24000 and len(samples)==3*2400+round(.18*sr)+round(.45*sr)
    assert samples[0]==pytest.approx(.1,abs=.001)
    assert samples[2400:2400+round(.18*sr)].max()==0
    assert samples[-1]==pytest.approx(.6,abs=.001)
    mp3=book.synthesize(moved,"Sách",rs,dict(cfg,format="mp3"),{},Job(),stats(),True)
    assert mp3.suffix==".mp3" and mp3.stat().st_size>0 and len(calls)==6
    again=book.synthesize(moved,"Sách",rs,cfg,{},Job(),stats(),True)
    assert out!=again and out.exists()
    edited=[dict(r) for r in rs]; edited[1]["text"]="Đã sửa."
    with pytest.raises(ValueError): book.synthesize(moved,"Sách",edited,cfg,{},Job(),stats(),True)
    book.synthesize(moved,"Sách",edited,cfg,{},Job(),stats())
    assert len(calls)==7

def test_ui_book_reopen(tmp_path,monkeypatch):
    from app.main_window import QApplication,Window
    import app.book_tab as tab
    monkeypatch.setattr(tab,"DATA",tmp_path)
    from PySide6.QtCore import QSettings
    QSettings("VietDubPro","Books27").clear()
    a=QApplication.instance() or QApplication([])
    w=Window();w.ask=lambda *_: True
    film=w.studio.cfg()
    w.tabs.setCurrentIndex(w.book_index)
    b=w.book
    b.name.setText("Truyện ngắn")
    b.source.setPlainText("Một câu. Hai câu.\n\nMột đoạn nữa.")
    b.segment()
    b.backend.setCurrentText("Piper")
    b.rate.setValue(1.2)
    b.save_clicked()
    project=b.home
    expected=b.rows()
    assert w.studio.cfg()==film
    w.close()
    w=Window(); w.ask=lambda *_: True
    assert w.book.home==project and w.book.rows()==expected
    assert w.book.rate.value()==1.2 and w.book.backend.currentText()=="Piper"
    w.close()

def test_auto_selected_ocr(tmp_path,clip,monkeypatch):
    from app.main_window import QApplication,Window
    from core import subtitle_detector
    from core.precision import DEEP
    from core.subtitle_processor import cue
    from test_process15 import wait
    a=QApplication.instance() or QApplication([])
    w=Window(); w.ask=lambda *_: True
    errors=[]; w.alert=errors.append
    w.load(clip["path"]);wait(a,w)
    w.importer.set_roi((0,.75,1,1),True)
    w.options.ocr_engine.setCurrentText(DEEP)
    w.ocr.fps.setCurrentText("2")
    w.ocr.conf.setValue(.71)
    w.ocr.intro.setText("00:00:000");w.ocr.outro.setText("00:00:000")
    w.ocr.merge.setChecked(True);w.ocr.noise.setChecked(False)
    for k in ("first","second","ai","polish","render"):w.options.checks[k].setChecked(False)
    w.output.name.setText("Phim")
    w.output.path.setText(str(tmp_path))
    calls=[]
    def scan(v,roi,backend,rate,threshold,j,*args,**kw):
        calls.append((backend,rate,threshold,roi,kw))
        return [dict(cue(1,2,"Xin chào các bạn."),id=1)]
    monkeypatch.setattr(subtitle_detector,"scan",scan)
    w.auto_process();wait(a,w)
    assert not errors,errors
    assert w.ocr.engine.currentText()==DEEP and w.options.ocr_engine.currentText()==DEEP
    assert calls and calls[0][0]==DEEP and calls[0][2]==pytest.approx(.71)
    assert calls[0][4]["dedupe"] and not calls[0][4]["filter_noise"]
    assert w.editor.table.rowCount()==1
    w.close()

def test_book_ui_pause_resume(tmp_path,monkeypatch):
    from app.main_window import QApplication,Window
    from test_process15 import wait
    from PySide6.QtCore import QSettings
    import app.book_tab as tab
    monkeypatch.setattr(tab,"DATA",tmp_path)
    QSettings("VietDubPro","Books27").clear()
    a=QApplication.instance() or QApplication([])
    calls=[]
    def fake(tasks,secret,j,st,allowed,retry):
        for p,t,o in tasks:
            if not valid(p):
                calls.append(t)
                sf.write(str(p),np.ones(1200,dtype="float32")*.1,24000)
                if len(calls)==1:
                    raise Cancelled()
        return [p for p,_,_ in tasks]
    monkeypatch.setattr(vm,"generate",fake)
    w=Window(); w.ask=lambda *_: True
    errors=[];w.alert=errors.append
    w.tabs.setCurrentIndex(w.book_index)
    b=w.book
    b.backend.setCurrentText("Piper")
    b.source.setPlainText("Một câu.\n\nHai câu.\n\nBa câu.")
    b.segment()
    b.start()
    wait(a,w)
    assert not errors and not b.resume_button.isHidden()
    assert len(calls)==1
    w.close()
    w=Window();w.ask=lambda *_: True;w.alert=errors.append
    w.tabs.setCurrentIndex(w.book_index)
    b=w.book
    assert not b.resume_button.isHidden()
    b.start()
    wait(a,w)
    assert not errors,errors
    assert len(calls)==3 and b.last_output.is_file()
    w.close()

@pytest.mark.parametrize("use_qwen",[False,True])
def test_auto_translation_choice(tmp_path,clip,monkeypatch,use_qwen):
    from app.main_window import QApplication,Window
    from core import subtitle_detector, translate, offline_nmt, builtin_qwen
    from core.subtitle_processor import cue
    from test_process15 import wait
    a=QApplication.instance() or QApplication([])
    w=Window();w.ask=lambda *_: True
    errors=[];w.alert=errors.append
    w.load(clip["path"]);wait(a,w)
    w.importer.set_roi((0,.75,1,1),True)
    w.ocr.engine.setCurrentText("Anh")
    chosen=builtin_qwen.NAME if use_qwen else offline_nmt.NAME
    w.ocr.language_translator.setCurrentText(chosen)
    w.ocr.intro.setText("00:00:000");w.ocr.outro.setText("00:00:000")
    for k in ("first","second","ai","polish","render"):w.options.checks[k].setChecked(False)
    w.output.name.setText("Phim");w.output.path.setText(str(tmp_path))
    monkeypatch.setattr(builtin_qwen,"ready",lambda:True)
    monkeypatch.setattr(subtitle_detector,"scan",lambda *a,**kw:[dict(cue(1,2,"Hello."),id=1)])
    called=[]
    def trans(rows,lang,model,key,job):
        called.append((lang,model))
        return [([r],dict(r,text="Xin chào.")) for r in rows]
    monkeypatch.setattr(translate,"translate",trans)
    w.auto_process();wait(a,w)
    assert not errors,errors
    assert called==[("Anh",chosen)] and w.ocr.language_translator.currentText()==chosen
    assert w.editor.rows()[0]["text"]=="Xin chào."
    w.close()
