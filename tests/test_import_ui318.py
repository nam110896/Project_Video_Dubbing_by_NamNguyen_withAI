"""Run with QT_QPA_PLATFORM=offscreen and an isolated LOCALAPPDATA."""
import os
from pathlib import Path
from unittest.mock import Mock
from PySide6.QtWidgets import QApplication, QPushButton, QDialog
from app.main_window import Window
from app import import310 as ui
from core.subtitle_manager import read_txt, read_srt, srt


def test_import_dialog(tmp_path, monkeypatch):
    app=QApplication.instance() or QApplication([])
    w=Window()
    w.video={'path':str(tmp_path/'movie.mp4'),'duration':1500}
    w.workspace.flush=Mock(return_value=True)
    w.workspace.home=tmp_path
    e=w.editor
    e.jump=lambda *a:None
    p=tmp_path/'movie.srt'
    p.write_text('7\n00:00:01,000 --> 00:00:02,500\n[Vai C] Hello',encoding='utf16')
    if os.environ.get('SAMPLE_SRT'):
        p=Path(os.environ['SAMPLE_SRT'])
    reference=read_txt(p) if os.environ.get('SAMPLE_SRT') else [dict(id=7,start=1,end=2.5,speaker='C',text='Hello')]
    actions=['srt',0,'srt',1]
    def execute(d):
        answer=actions.pop(0)
        if isinstance(answer,str):
            assert not d.findChild(QPushButton,'import_plain').isEnabled()
            d.findChild(QPushButton,'import_'+answer).click()
            return d.result()
        return answer
    monkeypatch.setattr(QDialog,'exec',execute)
    monkeypatch.setattr(ui.QFileDialog,'getOpenFileName',lambda *args:(str(p),''))
    assert not e.load() and not e.rows() and not (tmp_path/'Transcript').exists()
    assert e.load()
    assert p.name in e.source310.text() and 'movie.mp4' in e.source310.text()
    def signature(rows):
        return [tuple(r[k] for k in ('id','start','end','speaker','text')) for r in rows]
    assert signature(e.rows())==signature(reference)
    assert signature(read_txt(tmp_path/'Transcript/original.txt'))==signature(reference)
    srt(tmp_path/'out.srt',e.rows(),sequential=True)
    after=read_srt(tmp_path/'out.srt')
    assert [(r['start'],r['end'],r['text']) for r in after]==[(r['start'],r['end'],r['text']) for r in reference]
    print('Verified rows',len(after))
    assert not actions
    monkeypatch.setattr(ui,'preview',lambda *args:1)
    result=ui.prepare(e,e.rows()[:1],1500,'vietcheck','BO | 0\n1 | Updated','checked.txt')
    assert result[0][0]['text']=='Updated'
    w.deleteLater()
    app.processEvents()
