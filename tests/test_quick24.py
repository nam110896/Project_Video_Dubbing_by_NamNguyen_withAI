from pathlib import Path
import subprocess, time, shutil
import numpy as np
import pytest
from core import quick24
from core.video_reader import Job, probe, Cancelled
from core.video_exporter import export
from core.subtitle_processor import cue

@pytest.mark.parametrize("compact", [True,False])
def test_restart(tmp_path, monkeypatch, opt, compact):
    monkeypatch.setattr(quick24, "SECONDS", 2)
    j=Job()
    movie=tmp_path/"movie.mp4"
    speech=tmp_path/"speech.mp3"
    j.run(["-f","lavfi","-i","color=s=160x120:r=25:d=7","-f","lavfi","-i",
           "sine=frequency=440:duration=7","-ac","2","-c:a","aac","-c:v","libx264",movie])
    j.run(["-f","lavfi","-i","sine=frequency=833:duration=7","-c:a","libmp3lame",speech])
    v=probe(movie,j)
    rows=[dict(cue(0,1.5,"Xin chào"),id=1)]
    settings=dict(opt,track=str(speech),quick_mp4=True,fast_export=compact)
    def run(job):
        return export(v,rows,[],settings,tmp_path,"result",job)
    j.project_root=tmp_path/"A"
    def stop(f,msg):
        if msg.startswith("Đã lưu AAC"):
            j.cancel()
    j.report=stop
    with pytest.raises(Cancelled):
        run(j)
    root=tmp_path/"B"
    shutil.move(j.project_root,root)
    j=Job()
    j.project_root=root
    out=run(j)
    assert j.mix_hits in (1,2)  # segments in flight at Cancel may also be saved
    assert probe(out,j)["duration"]==pytest.approx(7,abs=.05)
    def decode(p):
        return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(p),
            "-ac","1","-ar","24000","-f","f32le","-"]),dtype="<f4")
    pcm=decode(out)
    assert abs(len(pcm)-7*24000)<=1100
    for k in [2,4,6]:
        x=pcm[k*24000-2400:k*24000+2400]
        assert np.max(abs(np.diff(x)))<.12
        assert np.std(x.reshape(-1,240),axis=1).min()>.045
    cache=root/"State"/"Mix24"
    next(cache.glob("*.aac")).write_bytes(b"bad")
    run(j)
    assert j.mix_hits==3
    assert np.array_equal(pcm,decode(run(j)))
    assert j.mix_hits==4

def test_benchmark(tmp_path,opt):
    j=Job()
    j.project_root=tmp_path/"A"
    p=tmp_path/"movie.mp4"
    j.run(["-f","lavfi","-i","color=s=160x120:r=25:d=301","-f","lavfi","-i",
           "sine=frequency=440:duration=301","-ac","2","-c:a","aac","-c:v","libx264",p])
    audio=tmp_path/"speech.mp3"
    j.run(["-f","lavfi","-i","sine=frequency=880:duration=301",audio])
    v=probe(p,j)
    for i in range(2):
        t=time.monotonic()
        export(v,[dict(cue(0,1.5,"Xin chào"),id=1)],[],dict(opt,track=str(audio),quick_mp4=True,fast_export=True),tmp_path,"bench",j)
        print("time",i,time.monotonic()-t)
        assert j.mix_hits==2*i

def test_changed_window(tmp_path,monkeypatch,opt):
    import soundfile as sf
    monkeypatch.setattr(quick24,"SECONDS",3)
    j=Job()
    j.project_root=tmp_path/"project"
    voice=tmp_path/"voice.wav"
    x=np.zeros(24000*9,dtype=np.float32)
    def mix():
        sf.write(voice,x,24000,subtype="FLOAT")
        quick24.cached_mix(dict(duration=9,audio=None),voice,dict(fast_export=True),tmp_path,j)
    mix()
    assert j.mix_hits==0
    x[4*24000:4*24000+100]=.1
    mix()
    assert j.mix_hits==2
