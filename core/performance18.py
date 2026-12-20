"""Local scheduling preferences. No project state or voice identity is stored here."""
import gc
import datetime
import json
import os
import sys
import time
from . import properties17 as sensors
from config.settings import DATA

G = 1024**3
FILE = DATA / "performance18.json"
MODES = ("Auto Optimize", "Low Memory", "Balanced", "Maximum Performance", "Custom")
LOCAL = ("VieNeu-TTS", "Piper")


def load():
    try:
        d = json.loads(FILE.read_text("utf8"))
        if d["mode"] in MODES and type(d["limit"]) is int and 1 <= d["limit"] <= 10:
            return d["mode"], d["limit"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return MODES[0], 2


def save(mode, limit, comparison=None):
    from .subtitle_manager import atomic
    if mode not in MODES or not 1 <= limit <= 10:
        raise ValueError("Cấu hình hiệu suất không hợp lệ")
    data = dict(mode=mode, limit=limit)
    if comparison is not None:
        data["last_comparison"] = comparison
    atomic(FILE, json.dumps(data, ensure_ascii=False))


def memory():
    try:
        total, free, _ = sensors.ram_process()
        return total, free
    except (OSError, ValueError, KeyError, AttributeError):
        return None, None


def policy_limits(mode, cap):
    return {MODES[1]:(2,1.5,12), MODES[2]:(4,3,32),
            MODES[3]:(8,5,50), MODES[4]:(cap,1.5,24)}[mode]


def profile(total, free, cores, choice, cap, busy=False):
    cores = max(1, cores or 1)
    size = (total or 0)/G
    mode = choice
    if mode == MODES[0]:
        mode = MODES[1] if size <= 9 or cores <= 4 else MODES[2] if size < 24 or cores < 12 else MODES[3]
    maximum, reserve, batch = policy_limits(mode,cap)
    cpu_budget = max(1, cores - (1 if cores <= 4 else 2))
    count = min(maximum, max(1,cpu_budget//2 if mode!=MODES[1] else cores//2))
    if free is None:
        count = 1
    else:
        count = min(count, max(1,int((free/G-reserve)/0.75)))
    if busy:
        count = max(1,count//2)
    threads = max(1,min(3 if mode==MODES[1] else 4,cpu_budget//count))
    if busy:
        threads = min(threads,2)
    return dict(mode=mode,workers=count,threads=threads,batch=batch,reserve_gib=reserve)


def current(busy=False):
    return profile(*memory(),os.cpu_count(),*load(),busy)


def describe(total, free, cores, choice, cap):
    p = profile(total, free, cores, choice, cap)
    return dict(selected=choice, mode=p["mode"], worker_cap=policy_limits(p["mode"],cap)[0],
                workers=p["workers"], threads=p["threads"], reserve_gib=p["reserve_gib"],
                ocr_threads=min(3,p["threads"]), nmt_max_batch=4 if p["mode"]=="Low Memory" else 16)


def apply_comparison(mode, limit):
    """Compare both policies against one measurement, then atomically save both."""
    total, free = memory()
    cores = os.cpu_count()
    old, old_cap = load()
    snapshot = dict(schema=1, captured_local=datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                    ram_total_bytes=total, ram_available_bytes=free, logical_cores=cores,
                    before=describe(total,free,cores,old,old_cap),
                    after=describe(total,free,cores,mode,limit))
    save(mode,limit,snapshot)
    return snapshot


def last_comparison():
    """Read validated technical fields only. Older preference files have no comparison."""
    try:
        d=json.loads(FILE.read_text("utf8"))["last_comparison"]
        if d["schema"]!=1:
            return None
        captured=datetime.datetime.fromisoformat(d["captured_local"]).isoformat(timespec="seconds")
        result=dict(schema=1,captured_local=captured)
        for k in ("ram_total_bytes","ram_available_bytes","logical_cores"):
            v=d[k]
            if v is not None and (type(v) is not int or v<0):
                return None
            result[k]=v
        for side in ("before","after"):
            p=d[side]
            if p["selected"] not in MODES or p["mode"] not in MODES[1:]:
                return None
            clean=dict(selected=p["selected"],mode=p["mode"])
            for k in ("worker_cap","workers","threads","ocr_threads","nmt_max_batch"):
                v=p[k]
                if type(v) is not int or not 1<=v<=64:
                    return None
                clean[k]=v
            if p["reserve_gib"] not in (1.5,3,5):
                return None
            clean["reserve_gib"]=p["reserve_gib"]
            result[side]=clean
        return result
    except (OSError,ValueError,KeyError,TypeError,OverflowError):
        return None


def release():
    # Called only at task boundaries or while the application's worker is idle.
    nmt=sys.modules.get("core.offline_nmt")
    if nmt is not None:
        nmt._cache.clear()
    qwen=sys.modules.get("core.builtin_qwen")
    if qwen is not None:
        qwen.release()
    server=sys.modules.get("core.ai_storage")
    if server is not None:
        server.stop()
    gc.collect()


def boundary():
    total, free=memory()
    if profile(total,free,os.cpu_count(),*load())["mode"]==MODES[1] or (free is not None and free<2*G):
        release()


def guard(job, fraction):
    """Auto-wait only for critical RAM. Manual pause always raises Cancelled."""
    _,free=memory()
    if free is None or free>=500*1024**2:
        return
    release()
    while True:
        job.check()
        _,free=memory()
        if free is None or free>=G:
            return
        job.report(fraction,"Tạm chờ RAM • giữ tiến độ • tự tiếp tục khi còn 1 GiB • có thể bấm Tạm dừng")
        for _ in range(10):
            job.check()
            time.sleep(.2)


class Load:
    def __init__(self):
        self.previous=None
        self.high=0

    def busy(self):
        try:
            cpu=sensors.cpu_times()
        except (OSError, AttributeError, ValueError):
            return False
        old,self.previous=self.previous,cpu
        if cpu and old and cpu[0]>old[0]:
            usage=1-(cpu[1]-old[1])/(cpu[0]-old[0])
            self.high=self.high+1 if usage>.95 else 0
        return self.high>=2


def record_bench(results):
    from .subtitle_manager import atomic
    atomic(DATA/"local_benchmark18.json",json.dumps(results,ensure_ascii=False))


def previous_bench():
    try:
        result=json.loads((DATA/"local_benchmark18.json").read_text("utf8"))
        fields=("backend","audio_seconds_per_second","model_load_seconds","synthesis_seconds","audio_seconds","nano_steps","nano_threads","workers","error")
        return [{k:v for k,v in d.items() if k in fields} for d in result if isinstance(d,dict) and d.get("backend") in LOCAL]
    except (ValueError,TypeError,OSError):
        return []


ENGINES = ("VieNeu-TTS", "Piper", "Local API", "Edge TTS", "Azure", "Google")


def engine_workers(kind, policy, requested=1):
    """Concurrent sentences share a pool across A/B/C. Never raise a service cap."""
    budget = policy["workers"]
    if kind in LOCAL:
        return budget
    return max(1, min(budget, int(requested)))


def preview_modes(custom_limit, counts):
    total, free = memory()
    cores = os.cpu_count()
    choices = {}
    for mode in MODES:
        plan = describe(total, free, cores, mode, custom_limit)
        plan["by_engine"] = {kind: engine_workers(kind, plan, counts.get(kind,1))
                             for kind in ENGINES}
        choices[mode] = plan
    return choices
