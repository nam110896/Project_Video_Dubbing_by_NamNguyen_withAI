"""Acceptance check: do lines land on their timestamps across a long export? Needs ffmpeg on PATH.

Usage: python scripts/check_sync.py <repo> <minutes> plain|quick
"""
import os, sys, tempfile, subprocess, json, time, shutil
from pathlib import Path
repo, minutes, mode = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp()
sys.path.insert(0, repo)
import numpy as np, soundfile as sf
from core import video_exporter
from core.video_reader import Job, probe
work = Path(tempfile.mkdtemp()); d = minutes*60
src = work/"s.mp4"
subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"color=c=navy:s=160x90:r=30:d={d}","-f","lavfi","-i",f"anoisesrc=r=44100:a=0.1:seed=1:d={d}",
    "-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(src)],check=True)
starts = sorted({float(x) for x in range(5,d-5,30)} | {k-0.4 for k in range(300,d,300)} | {k+0.3 for k in range(300,d-5,300)} | {d-3.0})
sf.write(work/"v.wav",(0.4*np.sin(2*np.pi*440*np.arange(12000)/24000)).astype("float32"),24000)
rows=[dict(start=a,end=a+0.6,text="x",speaker="A") for a in starts]; paths=[work/"v.wav"]*len(rows)
opt=dict(mode=1,voice=1,original=0,music=1,dialog=1,low=.85,high=1.2,normalize=False,fade=0,quality=0,quick_mp4=mode=="quick",quick_original_pct=0)
out=work/"out";out.mkdir()
t=time.time(); res=video_exporter.export(probe(src,Job()),rows,paths,opt,out,"sync",Job()); wall=time.time()-t
subprocess.run(["ffmpeg","-v","error","-y","-i",str(res),"-vn","-ac","1","-ar","24000",str(work/"a.wav")],check=True)
audio,sr=sf.read(work/"a.wav",dtype="float32")
err=[]; missed=0
for a in starts:
    lo=int((a-0.08)*sr); hit=np.flatnonzero(np.abs(audio[lo:int((a+0.5)*sr)])>0.1)
    if not len(hit): missed+=1; continue
    err.append((lo+hit[0])/sr-a)
info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","stream=codec_type,duration","-of","json",str(res)]))
dur={s["codec_type"]:float(s["duration"]) for s in info["streams"]}
err=np.array(err)*1000
print(json.dumps(dict(mode=mode,minutes=minutes,lines=len(starts),missed=missed,offset_ms_min=round(float(err.min()),1),offset_ms_max=round(float(err.max()),1),
    first=round(float(err[0]),1),last=round(float(err[-1]),1),video_s=round(dur["video"],3),audio_s=round(dur["audio"],3),wall=round(wall,1))))
shutil.rmtree(work)
