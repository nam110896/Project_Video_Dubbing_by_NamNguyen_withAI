"""Linux-only export benchmark (needs psutil and ffmpeg on PATH). Synthetic video and voices.

Usage: python scripts/benchmark.py <repo> <minutes> plain|normalize|quick|reencode
Prints one JSON line. Run two checkouts with the same arguments to compare them.
"""
import sys, os, json, time, shutil, threading, subprocess, tempfile, resource
from pathlib import Path
repo, minutes, scenario = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp(prefix="lad")
sys.path.insert(0, repo)
import numpy as np, soundfile as sf, psutil, hashlib
from core import audio_sync, audio_mixer, video_exporter
from core.video_reader import Job, probe

B = Path(tempfile.gettempdir()) / "vietdub-bench"; B.mkdir(exist_ok=True)
duration = minutes * 60
src = B / f"src{minutes}.mp4"
if not src.exists():
    subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"testsrc2=size=640x360:rate=30:duration={duration}",
        "-f","lavfi","-i",f"anoisesrc=r=44100:a=0.1:seed=1:d={duration}","-ac","2","-c:v","libx264","-preset","ultrafast",
        "-g","60","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(src)], check=True)
# one line every 4 s, 3 s window; 2 of 5 voices are longer than the window and need atempo
lengths = [2.5, 3.6, 2.8, 3.9, 2.2]
work = Path(tempfile.mkdtemp(dir=B, prefix="run"))
(work/"voices").mkdir()
rows, paths = [], []
for i in range(duration // 4):
    rows.append(dict(start=4*i+0.5, end=4*i+3.5, text=f"Câu {i}", speaker="A"))
    n = int(24000 * lengths[i % 5]); t = np.arange(n)/24000
    p = work/"voices"/f"{i}.wav"
    sf.write(p, (0.4*np.sin(2*np.pi*(180+i%200)*t)*(0.6+0.4*np.sin(2*np.pi*3*t))).astype("float32"), 24000)
    paths.append(p)

stages, calls = {}, [0]
def timed(name, f):
    def g(*a, **k):
        t = time.perf_counter()
        try: return f(*a, **k)
        finally: stages[name] = stages.get(name, 0) + time.perf_counter() - t
    return g
audio_mixer.timeline = timed("sync", audio_mixer.timeline)
audio_mixer.envelope = timed("envelope", audio_mixer.envelope)
video_exporter.mix = timed("mix_total", video_exporter.mix)
run0 = Job.run
def run(self, args, *a, **k):
    s = list(map(str, args)); calls[0] += 1
    name = ("probe" if k.get("probe") else "atempo" if any("atempo" in x for x in s)
            else "final_mux" if any(x.endswith("_vietnamese_dubbed.mp4") for x in s)
            else "premix" if any(x.endswith("mix.wav") for x in s) else "other_ffmpeg")
    t = time.perf_counter()
    try: return run0(self, args, *a, **k)
    finally: stages[name] = stages.get(name, 0) + time.perf_counter() - t
Job.run = run

peak = dict(rss=0, temp=0)
me, stop = psutil.Process(), threading.Event()
out = work/"out"; out.mkdir()
def sample():
    while not stop.wait(0.1):
        total = 0
        for p in [me, *me.children(recursive=True)]:
            try: total += p.memory_info().rss
            except psutil.Error: pass
        peak["rss"] = max(peak["rss"], total)
        size = 0
        for root, _, files in os.walk(out):
            for f in files:
                try: size += os.path.getsize(os.path.join(root, f))
                except OSError: pass
        peak["temp"] = max(peak["temp"], size)

v = probe(src, Job())
opt = dict(mode=1, voice=1, original=.3, music=.8, dialog=.1, low=.85, high=1.2, normalize=scenario!="plain", fade=.05,
           quality=23 if scenario=="reencode" else 0, quick_mp4=scenario=="quick", quick_original_pct=30)
def cpu():
    a, b = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime
def io():
    d = me.io_counters(); return d.read_chars if hasattr(d,"read_chars") else 0, d.write_chars if hasattr(d,"write_chars") else 0
t = threading.Thread(target=sample); t.start()
c0, i0, t0 = cpu(), io(), time.perf_counter()
result = video_exporter.export(v, rows, paths, opt, out, "bench", Job())
wall = time.perf_counter() - t0
c1, i1 = cpu(), io()
stop.set(); t.join()
def md5(kind):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(result),"-map",f"0:{kind}:0","-f","md5","-"]).decode().strip()[4:]
print(json.dumps(dict(repo=Path(repo).name, minutes=minutes, scenario=scenario, wall=round(wall,2), cpu=round(c1-c0,1),
    cpu_pct=round(100*(c1-c0)/wall/os.cpu_count()), rss_mb=round(peak["rss"]/2**20), temp_mb=round(peak["temp"]/2**20),
    read_mb=round((i1[0]-i0[0])/2**20), write_mb=round((i1[1]-i0[1])/2**20), runs=calls[0],
    stages={k: round(x,2) for k,x in stages.items()}, audio=md5("a"), video=md5("v"))))
shutil.rmtree(work); shutil.rmtree(os.environ["LOCALAPPDATA"], ignore_errors=True)
