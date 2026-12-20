import pytest, numpy as np, soundfile as sf, subprocess
from core.video_reader import Job, probe
from core.video_exporter import export
from core.subtitle_processor import cue
from core.media21 import render

def tone(path,f):
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:a:0","-ac","2","-ar","48000","-f","f32le","-"])
    x=np.frombuffer(pcm,dtype="<f4").reshape(-1,2)[12000:60000,0]
    return abs(np.fft.rfft(x)[f])*2/len(x)

def stream(path):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:v:0","-c:v","copy","-f","hash","-"])

@pytest.mark.parametrize("mode",["quick","normal","silent","auto","short","av1","hevc"])
def test_mp4(mode,tmp_path,opt):
    j=Job()
    movie=tmp_path/"source.mp4"
    a=[] if mode=="silent" else ["-f","lavfi","-i","sine=frequency=440:duration=2","-ac","2","-c:a","aac"]
    codec={"av1":["libaom-av1","-cpu-used","8","-threads","2"],"hevc":["libx265","-x265-params","pools=1:frame-threads=1"]}.get(mode,["libx264"])
    j.run(["-f","lavfi","-i","color=s=160x120:r=25:d=2",*a,"-c:v",*codec,movie])
    v=probe(movie,j)
    speech=tmp_path/"voice.wav"
    sf.write(speech,.1*np.sin(2*np.pi*880*np.arange(36000)/24000),24000)
    rows=[dict(cue(0,1.5,"Xin chào"),id=1)]
    settings=dict(opt,quick_mp4=mode!="normal",mode=1 if mode=="normal" else 2,voice=.3,original=.2,dialog=1,music=1,fade=0,normalize=mode!="normal",quality=23,loud=True,rate=1,extend=False,overlap=True,reach=1)
    if mode=="short": settings["track"]=str(speech)
    saved=settings.copy()
    if mode=="auto":
        out,peak=render(v,rows,[speech],settings,{},tmp_path/"movie.mp4",j)
        assert peak is None
    else:
        out=export(v,rows,[speech],settings,tmp_path,"movie",j)
    assert saved==settings
    assert probe(out,j)["duration"]==pytest.approx(2,abs=.1)
    if mode!="normal":
        assert stream(out)==stream(movie)
    if mode!="silent":
        assert tone(out,440)/tone(movie,440)==pytest.approx(.2 if mode=="normal" else .5,abs=.035)
    assert tone(out,880)/tone(speech,880)==pytest.approx(.3 if mode=="normal" else 1,abs=.05)

def test_settings(tmp_path):
    from app.main_window import Window,QApplication
    app=QApplication.instance() or QApplication([])
    w=Window()
    saved=w.mixer.cfg()
    assert not w.output.mp4_mode.currentIndex()
    w.output.mp4_mode.setCurrentIndex(1)
    d=w.workspace.snapshot()
    assert d['quick_mp4']
    w.output.mp4_mode.setCurrentIndex(0)
    w.workspace.apply(d)
    assert w.output.mp4_mode.currentIndex()==1 and w.mixer.cfg()==saved
    d.pop('quick_mp4')
    w.workspace.apply(d)
    assert w.output.mp4_mode.currentIndex()==0
    w.workspace.flush=lambda *_:True
    w.close()

def test_auto_settings23():
    from app.main_window import Window,QApplication
    app=QApplication.instance() or QApplication([])
    w=Window()
    o=w.options
    o.checks["render"].setChecked(True)
    o.mp4_mode.setCurrentIndex(0)
    o.mix_levels["original"].setValue(27)
    o.mix_levels["voice"].setValue(83)
    saved=w.mixer.cfg()
    o.mp4_mode.setCurrentIndex(1)
    assert w.output.mp4_mode.currentIndex()==1
    assert o.normal_mix.isHidden() and not o.normal_mix.isEnabled()
    assert "MP4 Nhanh" in w.ocr.auto_mp4.text()
    assert "50%" in w.ocr.auto_note.text()
    assert w.timing_options(w.studio.cfg())["quick_mp4"]
    o.checks["render"].setChecked(False)
    assert "Biên tập" in w.ocr.auto_mp4.text()
    o.checks["render"].setChecked(True)
    w.output.mp4_mode.setCurrentIndex(0)
    assert o.mp4_mode.currentIndex()==0 and o.normal_mix.isEnabled()
    assert "Bình thường" in w.ocr.auto_mp4.text()
    assert not w.timing_options(w.studio.cfg())["quick_mp4"]
    assert w.mixer.cfg()==saved and saved["original"]==.27 and saved["voice"]==.83
    w.workspace.flush=lambda *_:True
    w.close()
