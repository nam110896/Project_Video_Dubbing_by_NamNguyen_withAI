from pathlib import Path
import pytest
from app.main_window import Window, QApplication
from app import chat_txt
from core.subtitle_processor import cue
from core.subtitle_manager import stamp
from core.ocr_engine import FOREIGN
from core import gpt_review

def test_code_optional():
    rows=[cue(0, 1, "Chao", speaker="A"),cue(2,3,"Vâng",speaker="B")]
    lines=[f"{i} | {stamp(r['start'])} --> {stamp(r['end'])} | Vai {r['speaker']} | GIU | Chào bạn" for i,r in enumerate(rows,1)]
    for head in ("V6 | 2\n","VIETCHECK-OLD\nV6 | 2\n",""):
        result=head+"\n".join(lines)
        assert chat_txt.is_result(result)
        assert len(chat_txt.parse(rows,result))==2
    with pytest.raises(ValueError):
        chat_txt.parse(rows,"V6 | 2\n"+"\n".join(lines).replace("00:00:01,000","00:00:01,500"))
    assert "VIETCHECK-" not in chat_txt.package(rows).split("DỮ LIỆU PHỤ ĐỀ •")[-1]
    assert gpt_review.imported(rows,{"items":[{"id":i,"action":"keep","text":""} for i in (1,2)]})

def test_clean_ui():
    app=QApplication.instance() or QApplication([])
    w=Window()
    names=[w.tabs.tabText(i) for i in range(w.tabs.count())]
    assert names==["Video","Đọc chữ","Biên tập","Giọng AI","Trộn âm","Xuất","AI Translation Lab","Video Merger","Cài đặt","Thử giọng","Drive Connection","Cắt video","Property","Đọc sách"]
    assert w.audition.kind.count()==3
    for name in FOREIGN:
        w.ocr.engine.setCurrentText(name)
        assert w.ocr.auto_mp4.text().startswith("PROCESS LANGUAGE")
    w.ocr.engine.setCurrentText("Tesseract")
    assert w.ocr.auto_mp4.text().startswith("Auto Process")
    w.workspace.restore_tab({"tab":7})
    assert w.tabs.currentIndex()==6
    w.workspace.restore_tab({"tab_name":"Thử giọng"})
    assert w.tabs.currentIndex()==9
    w.close()

def test_two_panes():
    app=QApplication.instance() or QApplication([])
    w=Window()
    t=w.lab
    t.source.setPlainText("Hello\nGood morning")
    t.refresh(True)
    t.table.item(0,2).setText("Xin chào")
    t.table.item(1,2).setText("Chào buổi sáng")
    assert t.result.toPlainText()=="Xin chào\nChào buổi sáng"
    t.source.setPlainText("Different")
    assert not t.result.toPlainText()
    w.close()


@pytest.mark.parametrize("language", list(FOREIGN))
def test_ocr_language_loads(language):
    # Real local traineddata load for each dropdown language.
    from core.ocr_engine import OCR
    engine=OCR(language)
    assert engine.tess is not None


def test_process_english_real_ocr(tmp_path, monkeypatch):
    from PIL import Image, ImageFont, ImageDraw
    from core.video_reader import Job, probe
    from core import builtin_qwen, translate as tr
    from PySide6.QtCore import QTimer
    import time
    picture=Image.new("RGB",(960,540),"black")
    ImageDraw.Draw(picture).text((480,470),"Good morning",font=ImageFont.truetype("DejaVuSans.ttf",42),fill="white",anchor="mm")
    png=tmp_path/"english.png"
    picture.save(png)
    video=tmp_path/"english.mp4"
    Job().run(["-loop","1","-i",png,"-t","3","-r","10","-c:v","libx264","-threads","2",video])
    v=probe(video,Job())
    a=QApplication.instance() or QApplication([])
    w=Window()
    w.video=v
    w.importer.set_roi((.05,.75,.95,.99),True)
    w.ocr.engine.setCurrentText("Anh")
    w.ocr.language_translator.setCurrentText(builtin_qwen.NAME)
    w.ocr.conf.setValue(.3)
    w.options.checks["render"].setChecked(False)
    w.options.checks["second"].setChecked(False)
    w.output.path.setText(str(tmp_path))
    w.output.name.setText("english")
    monkeypatch.setattr(builtin_qwen,"ready",lambda: True)
    seen=[]
    def translate(rows,lang,model,key,j):
        seen.extend((lang,r["text"]) for r in rows)
        return [([r],dict(r,text="Chào buổi sáng")) for r in rows]
    monkeypatch.setattr(tr,"translate",translate)
    errors=[]
    w.alert=errors.append
    w.ask=lambda *_: True
    w.auto_process()
    limit=time.monotonic()+30
    while w.worker and time.monotonic()<limit:
        a.processEvents()
        time.sleep(.01)
    assert not w.worker and not errors, errors
    assert seen and seen[0][0]=="Anh" and "morning" in seen[0][1].lower()
    assert all(r["text"]=="Chào buổi sáng" for r in w.editor.rows())
    w.close()
