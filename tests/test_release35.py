from test_release33 import film,select
from app.main_window import Window
from app.editor35 import Replace,sort_view,rules,pattern
from core.subtitle_processor import cue
from PySide6.QtCore import Qt
import pytest
from pathlib import Path

def test_sort_replace(film):
    app,w=film
    e=w.editor
    e.fill([cue(i,i+1,"Toup 123!",c) for i,c in enumerate([.91,.21,.6])])
    t=e.table
    sort_view(e,4)
    assert t.verticalHeader().logicalIndex(0)==1
    e.limit35.setCurrentIndex(2)
    assert t.isRowHidden(0) and not t.isRowHidden(1)
    select(e,1,2)
    d=Replace(e)
    d.key.setText('toup 123')
    d.value.setText('soup cua')
    d.preview()
    assert len(d.results)==2
    d.t.item(1,0).setCheckState(Qt.Unchecked)
    d.apply()
    assert [r["text"] for r in e.rows()]==["Toup 123!","soup cua!","Toup 123!"]
    d.undo()
    assert e.rows()[1]['text']=='Toup 123!'
    sort_view(e,4)
    assert t.verticalHeader().logicalIndex(0)==0
    sort_view(e,1)
    assert [r["start"] for r in e.rows()]==[0,1,2]
    d.close()

def test_rules35():
    pairs=rules(Path('ocr_replacements.txt').read_text('utf8'))
    rx,sub=pattern(pairs,False,True)
    assert rx.sub(sub,'toup 123, Toup 1234')=='soup cua, Toup 1234'
    with pytest.raises(ValueError):rules('x=y\nx=z')

def test_saved35(film,clip,tmp_path):
    app,w=film
    w.info=lambda *_:None
    w.importer.set_roi((.1,.6,.9,.98),True)
    w.player.view.masks=[(.02,.01,.15,.08)]
    w.options.reload()
    w.output.quick_original_pct.setValue(37)
    w.ocr.conf.setValue(.71)
    w.options.make_default()
    w.ocr.conf.setValue(.91)
    w.options.restore_saved()
    assert w.ocr.conf.value()==.71
    other=Window()
    try:
        assert other.ocr.conf.value()==.71
        assert other.output.quick_original_pct.value()==37
        assert tuple(other.player.view.roi)==(.1,.6,.9,.98)
        assert tuple(other.player.view.masks[0])==(.02,.01,.15,.08)
        import shutil
        from test_process15 import wait
        new=tmp_path/"Other.mp4"
        shutil.copyfile(clip["path"],new)
        other.ask=lambda *_:False
        errors=[]
        other.alert=errors.append
        other.load(str(new))
        wait(app,other)
        assert not errors
        assert other.ocr.conf.value()==.71
        assert tuple(other.player.view.roi)==(.1,.6,.9,.98)
        assert tuple(other.video["masks"][0])==(.02,.01,.15,.08)
    finally:other.close()

def test_foreign35():
    if not Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc').exists():pytest.skip('Noto CJK')
    from PIL import Image,ImageDraw,ImageFont
    from core.ocr_engine import OCR
    from core.foreign35 import bands
    import numpy as np
    for lang,index,lines in [('Anh • Đa khung',0,['Hello my friend','Welcome home','See you soon']),('Anh',0,['Hello my friend','Welcome home','See you soon']),('Trung giản thể',2,['今天天气很好','我们一起去','明天再见']),('Trung phồn thể',3,['今天天氣很好','我們一起去','明天再見']),('Nhật',0,['こんにちは','今日は晴れです','また明日']),('Hàn',1,['안녕하세요','오늘 날씨가 좋아요','내일 만나요'])]:
     o=OCR(lang)
     for n in [1,2,3]:
      im=Image.new('RGB',(940,220),'#222630')
      f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',40,index)
      for i,t in enumerate(lines[:n]):ImageDraw.Draw(im).text((470,15+65*i),t,fill='white',font=f,anchor='mt')
      a=np.array(im)
      assert ''.join(o.read(a,(0,0,1,1))[0].split())==''.join(''.join(lines[:n]).split())

def test_large35(film):
    app,w=film
    e=w.editor
    e.fill([cue(i,i+1,"Toup 123!",(i*53%100)/100) for i in range(10000)])
    sort_view(e,4)
    t=e.table
    ids=[t.verticalHeader().logicalIndex(i) for i in range(t.rowCount())]
    assert ids==sorted(range(10000),key=lambda i:i*53%100)
    sort_view(e,None)
    assert t.verticalHeader().logicalIndex(7912)==7912
    d=Replace(e)
    d.key.setText("Toup 123")
    d.value.setText("soup cua")
    d.preview()
    assert len(d.results)==10000
    d.apply()
    assert all(r['text']=="soup cua!" and r["start"]==i for i,r in enumerate(e.rows()))
    d.close()
