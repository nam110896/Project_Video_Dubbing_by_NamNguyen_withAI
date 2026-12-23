"""Acceptance check (Linux): UI heartbeat while exporting, then Cancel and run again.

Usage: python scripts/check_ui.py <repo> <minutes>
"""
import os, sys, tempfile, subprocess, json, time, shutil
from pathlib import Path
repo, src_min = sys.argv[1], int(sys.argv[2])
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp(); os.environ["QT_QPA_PLATFORM"]="offscreen"
sys.path.insert(0, repo)
import numpy as np, soundfile as sf
from PySide6.QtCore import QTimer
from app.main_window import Window, QApplication
from core import video_exporter
from core.video_reader import probe, Job
app=QApplication.instance() or QApplication([])
work=Path(tempfile.mkdtemp()); d=src_min*60
src=work/"s.mp4"
subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"testsrc2=s=640x360:r=30:d={d}","-f","lavfi","-i",f"sine=d={d}",
    "-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(src)],check=True)
rows=[];paths=[]
for i in range(d//4):
    p=work/f"{i}.wav"; sf.write(p,(0.3*np.sin(2*np.pi*(200+i%100)*np.arange(int(24000*(3.6 if i%2 else 2.5)))/24000)).astype("float32"),24000)
    rows.append(dict(start=4*i+.5,end=4*i+3.5,text="x",speaker="A")); paths.append(p)
opt=dict(mode=1,voice=1,original=.3,music=.8,dialog=.1,low=.85,high=1.2,normalize=True,fade=.05,quality=23)
out=work/"out";out.mkdir(); v=probe(src,Job())
w=Window(); w.alert=lambda *a:None; w.info=lambda *a:None; w.ask=lambda *a:False; w.show()
def measure(cancel_after=None):
    gaps=[]; last=[time.monotonic()]; state={}
    def beat():
        n=time.monotonic(); gaps.append(n-last[0]); last[0]=n
    t=QTimer(); t.timeout.connect(beat); t.start(50)
    result=[]
    w.run(lambda j: video_exporter.export(v,rows,paths,opt,out,"ui",j), result.append)
    job=w.worker.job; start=time.monotonic(); clicks=0
    while w.worker:
        app.processEvents(); time.sleep(.005)
        if cancel_after and time.monotonic()-start>cancel_after and "c" not in state:
            state["c"]=time.monotonic(); w.cancel()
        assert time.monotonic()-start<1200
    t.stop()
    g=np.array(gaps)*1000
    r=dict(seconds=round(time.monotonic()-start,1),beats=len(g),gap_median_ms=round(float(np.median(g))),gap_p99_ms=round(float(np.percentile(g,99))),gap_max_ms=round(float(g.max())),completed=bool(result))
    if cancel_after: r["stop_s"]=round(time.monotonic()-state["c"],2)
    r["left_in_output"]=sorted(x.name for x in out.iterdir())
    r["ffmpeg_still_running"]=subprocess.run(["pgrep","-f",str(work)],capture_output=True).returncode==0
    return r
for name,arg in (("cancel",20),("rerun_after_cancel",None)):
    print(name,json.dumps(measure(arg)),flush=True)
res=next(out.iterdir()); mp4=next(res.glob("*.mp4"))
print("output_s",probe(mp4,Job())["duration"],"expected",d)
shutil.rmtree(work)
