import pytest,os
from pathlib import Path
from core import reader28 as rd,book27 as book,link28,precision
from core.video_reader import Job,probe
from app.main_window import QApplication,Window

def test_text():
    rows,notes=rd.split("Xin chào. I love you.\n\nHello, Minh Nguyen!\n\n快通知陛下\n\nTrang 4/354 http://motsach.info\n\nHôm nay tôi có tự do.")
    assert [r['text'] for r in rows if r['lang']=='en']==['I love you.','Hello,']
    assert 'Minh Nguyen!' in [r['text'] for r in rows if r['lang']=='vi']
    assert len(notes)==2
    assert max(len(x['text'].split()) for x in rows)<=15

def test_samples():
    base=Path(os.environ.get("DUB_SAMPLES","../../upload"))
    if not (base/'text5.txt').exists():pytest.skip("Optional original samples")
    for p in sorted(base.glob('text[1-5].txt')):
        rows,notes=rd.split(p.read_text(encoding='utf-8-sig'))
        s=' '.join(x['text'] for x in rows)
        assert 'http' not in s and '快通知' not in s and 'Test Designed' not in s and 'BU_001' not in s
        assert all(0<len(x['text'].split())<=15 for x in rows)
        if p.stem=='text5':assert 'tài chính' in s and 'khả năng' in s
        if p.stem in ('text4','text5'):assert not any(r['lang']=='en' for r in rows)

def test_drive(tmp_path,monkeypatch):
    link='https://drive.google.com/drive/folders/ABC_124-45?usp=sharing'
    assert link28.folder_id(link)=='ABC_124-45'
    for s in (link.replace('ABC','ư'),link.replace('drive.google.com','fake.test'),''):
        with pytest.raises(ValueError):link28.folder_id(s)
    calls=[]
    def fake(exe,args,j,*a):
        calls.append(args)
        return '{"IsDir":true,"ID":"ABC_124-45"}' if args[1]=='vietdub28:' else '{"Size":3,"ID":"file123"}'
    monkeypatch.setattr(link28,'run',fake)
    p=tmp_path/'Phim A.mp4';p.write_bytes(b'abc')
    assert 'file123' in link28.upload('tool',link,p,Job())
    assert all('ABC_124-45' in a for a in calls)
    assert p.read_bytes()==b'abc' and any('--immutable' in a for a in calls)

def test_vote():
    assert precision.english_vote(('He11o',.3),[('Hello',.9),('Hello',.87)])[0]=='Hello'
    assert precision.english_vote(('Room 12',.9),[('Room 13',.95)]*3)[0]=='Room 12'

def test_ui():
    a=QApplication.instance() or QApplication([])
    w=Window();w.ask=lambda *_:True
    w.ocr.engine.setCurrentText(precision.EN_DEEP)
    w.studio.backend.setCurrentText("Piper")
    w.studio.rate.setValue(1.2)
    w.book.shared.setChecked(True)
    assert w.book.rate.value()==1.2
    w.appearance.language.setCurrentIndex(1);w.appearance.theme.setCurrentIndex(1)
    assert w.tabs.tabText(w.book_index)=='Audiobook'
    assert w.ocr.engine.currentText()==precision.EN_DEEP
    w.appearance.language.setCurrentIndex(0);w.appearance.theme.setCurrentIndex(0)
    assert w.tabs.tabText(w.book_index)=='Đọc sách'
    w.close()

def test_mixed(tmp_path,monkeypatch):
    import soundfile as sf,numpy as np
    from tts import voice_manager as vm
    rows,_=rd.split("Xin chào. I love you. Xin chào.")
    settings=book.clean_options(dict(backend='Piper',voice='vi',english=rd.ENGLISH[1],format='wav'))
    calls=[]
    def make(tasks,secret,j,stats,allowed,retry):
        for p,t,o in tasks:
            calls.append((t,o['voice']))
            sf.write(str(p),np.full(4800,.3 if o['voice']=='vi' else .6),24000)
    monkeypatch.setattr(vm,'generate',make)
    root=book.create(tmp_path,'mix')
    p=book.synthesize(root,'mix',rows,settings,{},Job(),{})
    audio,sr=sf.read(str(p))
    assert len(calls)==3 and calls[-1][1]==rd.ENGLISH[1]
    assert audio[0]==pytest.approx(.3,abs=.001) and audio[-1]==pytest.approx(.3,abs=.001)
    assert max(audio)>.59

def test_english_ocr(tmp_path,monkeypatch):
    from PIL import Image,ImageDraw,ImageFont
    from core import ocr_engine,subtitle_detector
    base=Path('/usr/share/tesseract-ocr/5/tessdata')
    if not (base/'eng.traineddata').exists():pytest.skip("Requires Linux English OCR model")
    monkeypatch.setattr(ocr_engine,'MODELS',base)
    monkeypatch.setattr(ocr_engine,'model',lambda name:base/name)
    im=Image.new('RGB',(800,360),'black')
    ImageDraw.Draw(im).text((400,300),'Hello world',anchor='mm',font=ImageFont.truetype('DejaVuSans.ttf',42),fill='white')
    png=tmp_path/'en.png';im.save(png)
    v=tmp_path/'en.mp4';j=Job()
    j.run(['-loop',1,'-i',png,'-t',2,'-r',10,'-c:v','libx264','-threads',2,v])
    video=probe(v,j)
    r=subtitle_detector.scan(video,(0,.70,1,1),precision.EN_DEEP,2,.55,j,folder=tmp_path)
    assert 'hello world' in r[0]['text'].lower()

def test_filtered_foreign():
    text,notes=rd.clean("Bonjour à tous mes amis.\nGuten Morgen meine Freunde\nHola a todos mis amigos\nI love you.\nTôi yêu bạn.")
    assert 'Bonjour' not in text and 'Guten' not in text and 'Hola' not in text
    assert 'I love you' in text and 'Tôi yêu bạn' in text

def test_fix_old():
    rows=[dict(text='Xin chào',pause='paragraph')]
    opt=book.clean_options(dict(backend='Piper',voice='vi'))
    assert book.run_key(rows,opt)==book.run_key(rows,dict(opt,english=rd.ENGLISH[1]))
