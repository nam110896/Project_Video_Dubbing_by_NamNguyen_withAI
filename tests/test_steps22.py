from app.main_window import Window,QApplication
from test_workspace21 import wait
from PySide6.QtCore import QUrl
from pathlib import Path
from tts.multi import SAMPLE,VIE
import soundfile as sf

def test_stop_before_render(clip,tmp_path):
    a=QApplication.instance() or QApplication([])
    w=Window()
    w.show()
    w.load(clip['path'])
    wait(a,w)
    w.importer.set_roi((0,.75,1,1),True)
    w.ocr.engine.setCurrentText('Tesseract')
    w.ocr.conf.setValue(.4)
    w.options.checks['ai'].setChecked(False)
    w.options.checks['render'].setChecked(False)
    w.output.path.setText(str(tmp_path))
    w.auto_process()
    wait(a,w)
    assert len(w.editor.rows())==2 and not list(tmp_path.glob('*.mp4'))
    w.close()

def test_hear_sample():
    a=QApplication.instance() or QApplication([])
    w=Window()
    w.show()
    w.tabs.setCurrentIndex(9)
    a.processEvents()
    w.audition.kind.setCurrentText(VIE)
    w.audition.voice.setCurrentText('Ái Hân')
    assert w.audition.sample.text()==SAMPLE
    w.audition.listen()
    wait(a,w)
    assert sf.info(w.listen.source().toLocalFile()).duration>0
    w.audition.use()
    assert w.studio.cfg()['voices']['A']=='Ái Hân'
    w.close()
