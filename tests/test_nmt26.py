import time
import pytest
from core import offline_nmt as nmt, lab, google_modes as gm
from core.video_reader import Job, Cancelled

CFG = dict(language="Trung giản thể", batch=16, context=8192, prompt="")

def test_real_sample_all_languages():
    samples = [("Trung giản thể","快通知陛下"),("Trung phồn thể","快通知陛下"),
               ("Nhật","こんにちは。"),("Hàn","안녕하세요."),("Anh","Hello!")]
    for lang, source in samples:
        t=time.perf_counter()
        result=nmt.translate_texts([source],lang,Job())[0]
        print(lang, result, f"{time.perf_counter()-t:.3f}s")
        assert result and "▁" not in result and result != source
        if lang.startswith("Trung"):
            assert "hoàng thượng" in result.lower()

def test_real_batch_100_checkpoint(tmp_path):
    doc=lab.Document("\n\n".join(f"{i}\n00:00:{i%60:02},000 --> 00:00:{i%60:02},900\n[Vai B] 快通知陛下" for i in range(1,101)))
    job=Job()
    original=job.report
    def report(f,msg):
        original(f,msg)
        if f>=.16: job.cancel()
    job.report=report
    with pytest.raises(Cancelled):
        lab.run(tmp_path,doc,nmt.NAME,CFG,job)
    key=lab.result_key(nmt.NAME,CFG)
    assert len(lab.fetch(tmp_path,doc.key,key))==16
    t=time.perf_counter()
    assert lab.run(tmp_path,doc,nmt.NAME,CFG,Job())==0
    values={i:v[0] for i,v in lab.fetch(tmp_path,doc.key,key).items()}
    rendered=doc.render(values)
    assert len(values)==100
    assert [(r["id"],r["start"],r["end"],r["speaker"]) for r in lab.Document(rendered).rows]==[(r["id"],r["start"],r["end"],r["speaker"]) for r in doc.rows]
    print("Resume 84 cues",round(time.perf_counter()-t,3),"seconds")

def test_google_json_contract():
    assert gm.parse_json([[["Xin ", "Hello"],["chào!", "!"]], None, "en"])=="Xin chào!"
    for x in [None, [], [[]], [{"error": 429}], [[[None]]]]:
        with pytest.raises(ValueError): gm.parse_json(x)

def test_free_gui_no_confirm(monkeypatch):
    from app.main_window import QApplication,Window
    app=QApplication.instance() or QApplication([])
    w=Window()
    w.lab.source.setPlainText("Hello")
    w.lab.model.setCurrentText(gm.FREE)
    w.lab.language.setCurrentText("Anh")
    monkeypatch.setattr(w.workspace,"flush", lambda *_: True)
    prompts=[]
    monkeypatch.setattr(w,"ask",lambda message: prompts.append(message) or False)
    calls=[]
    monkeypatch.setattr(w,"run",lambda work,done,**kwargs: calls.append((work,done,kwargs)))
    w.lab.translate("all")
    assert not prompts and len(calls)==1 and calls[0][2]["stage"]=="lab"
    w.close()
