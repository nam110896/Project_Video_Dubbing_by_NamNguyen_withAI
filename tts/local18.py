"""A bounded queue of local synthesis jobs, one retained engine per thread."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import uuid
import os
from core import performance18 as perf
from core.video_reader import Cancelled
from core.feedback14 import reason
from .tts_cache import valid, spoken


def run(tasks, job, stats, allowed, retry_keys):
    from .voice_manager import Nano, Local
    job.check()
    backend=tasks[0][2]["backend"]
    from collections import OrderedDict
    pending=OrderedDict()
    cost=0
    for i,(p,text,opts) in enumerate(tasks,1):
        job.check()
        if p in pending or valid(p):
            stats["cached"]+=len(text)
        else:
            pending[p]=(i,text,opts)
            cost+=len(text)
    if cost>allowed:
        raise ValueError("Bộ nhớ đệm thay đổi. Vui lòng xác nhận lại.")
    output=[p for p,_,_ in tasks]
    if not pending:
        job.report(1,"Đã có đủ âm thanh")
        return output
    job.perf18_state="preparing"
    perf.boundary()
    local=threading.local()
    monitor=perf.Load()
    pool=None
    done=failures=0
    total=len(pending)
    first=""
    choice,cap=perf.load()
    busy=False
    monitor.busy()
    def work(p,text,opts):
        job.check()
        if not hasattr(local,"engine"):
            local.engine=Nano(threads=threads) if backend=="VieNeu-TTS" else Local()
        job.check()
        tmp=p.with_name(uuid.uuid4().hex+".wav")
        try:
            local.engine.speak(text,opts,tmp)
            if not spoken(tmp, text):
                raise ValueError("Không có âm thanh")
            # Commit a complete WAV even if pause arrived during synthesis.
            tmp.replace(p)
            return len(text)
        finally:
            tmp.unlink(missing_ok=True)
    try:
        while pending:
            job.check()
            size,free=perf.memory()
            if free is not None and free<500*1024**2:
                if pool:
                    pool.shutdown(wait=True)
                    pool=None
                job.perf18_state="waiting_ram"
                perf.guard(job,done/total)
                size,free=perf.memory()
            busy=busy or monitor.busy()
            cfg=perf.profile(size,free,os.cpu_count(),choice,cap,busy)
            # Downshift only during a run to avoid cyclic unloading/reloading.
            if pool is None or cfg["workers"]<workers or cfg["threads"]<threads:
                if pool:
                    pool.shutdown(wait=True)
                workers=min(cfg["workers"],len(pending))
                threads=cfg["threads"]
                job.tts_slots=workers
                job.perf18=dict(cfg,workers=workers,backend=backend)
                job.perf18_state="running"
                pool=ThreadPoolExecutor(max_workers=workers,thread_name_prefix="local-tts")
                job.report(done/total,f"{backend} • {workers} luồng • đang nạp mô hình")
            futures={}
            for _ in range(min(len(pending),cfg["batch"],workers)):
                job.check()
                p,(i,text,opts)=pending.popitem(last=False)
                futures[pool.submit(work,p,text,opts)]=(p,i)
            for f in as_completed(futures):
                job.check()
                p,i=futures[f]
                try:
                    stats["generated"]+=f.result()
                    if hasattr(job,"created"):
                        job.created(p)
                    if retry_keys is not None:
                        retry_keys.discard(p)
                except Cancelled:
                    raise
                except Exception as exc:
                    failures+=1
                    stats["failed"]+=1
                    first=first or f"dòng {i} • {reason(exc)}"
                    if retry_keys is not None:
                        retry_keys.add(p)
                    if workers==1 or (failures==done+1 and failures>=workers):
                        raise ValueError(f"{backend} • {first}. Đã giữ các câu đã tạo.") from None
                done+=1
                job.report(done/total,f"{backend} • {workers} luồng • {done}/{total} câu mới")
    finally:
        if pool:
            pool.shutdown(wait=True,cancel_futures=True)
        job.perf18_state="finished"
    if failures:
        raise ValueError(f"{backend} còn {failures} câu lỗi. {first}. Đã giữ cache.")
    return output
