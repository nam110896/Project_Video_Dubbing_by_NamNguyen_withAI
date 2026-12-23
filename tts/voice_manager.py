from .multi import Nano, Edge, EdgeError, VIE, EDGE
from .compatible import LoopbackSpeech
from .tts_cache import valid, spoken
from core.feedback14 import reason
from .local_tts import Local
from .google_tts import Google
from .azure_tts import Azure
from core.video_reader import Cancelled
import uuid, logging
import os, threading
from concurrent.futures import ThreadPoolExecutor, as_completed


def generate(tasks, secret, job, stats, allowed, retry_keys=None):
    job.tts_slots = 0
    if tasks and all(o["backend"]=="Piper" and o["voice"]=="Piper • en_US-lessac-medium" for _,_,o in tasks):
        from core.reader28 import generate_ordered
        return generate_ordered(tasks,secret,job,stats,allowed,retry_keys)
    if tasks and tasks[0][2]["backend"] in (VIE,"Piper") and not getattr(job,"regenerate",False) and all(o["backend"]==tasks[0][2]["backend"] for _,_,o in tasks):
        from .local18 import run
        return run(tasks, job, stats, allowed, retry_keys)
    if (len(tasks)>1 and tasks[0][2].get("workers",1)>1
            and tasks[0][2]["backend"] in ("Piper","Local API","Azure","Google")
            and all(o["backend"]==tasks[0][2]["backend"] for _,_,o in tasks)
            and not getattr(job,"regenerate",False)):
        from .edge_pool import run
        return run(tasks, job, stats, allowed, retry_keys, secret)
    if (len(tasks)>1 and tasks[0][2].get("edge_workers",1)>1
            and all(o["backend"] == EDGE for _,_,o in tasks) and not getattr(job,"regenerate",False)):
        from .edge_pool import run
        return run(tasks, job, stats, allowed, retry_keys)
    if tasks and all(o["backend"] == VIE for _,_,o in tasks) and tasks[0][2].get("nano_workers",1)>1 and not getattr(job,"regenerate",False):
        return generate_parallel(tasks,job,stats,allowed,retry_keys)
    engine = None
    spent = 0
    missing = []
    consecutive = 0
    for i, (p, text, opts) in enumerate(tasks):
        job.check()
        if not valid(p) or getattr(job, "regenerate", False):
            job.tts_slots = 1
            backend = opts["backend"]
            spent += len(text)
            if spent > allowed:
                raise ValueError("Bộ nhớ đệm thay đổi. Vui lòng xác nhận lại.")
            if engine is None:
                engine = (
                    Nano()
                    if backend == VIE
                    else Edge(job)
                    if backend == EDGE
                    else LoopbackSpeech(job)
                    if backend == "Local API"
                    else Local()
                    if backend == "Piper"
                    else (Azure if backend == "Azure" else Google)(secret)
                )
            tmp = p.with_name(uuid.uuid4().hex + ".wav")
            before = getattr(engine, "retries", 0)
            try:
                if backend in ("Google", "Azure"):
                    stats["requests"] += 1
                    if retry_keys is not None and p in retry_keys:
                        stats["retried"] += 1
                        retry_keys.remove(p)
                engine.speak(text, opts, tmp)
                if not spoken(tmp, text):
                    raise ValueError("Không có âm thanh.")
                if getattr(job, "regenerate", False) and p.exists():
                    import shutil

                    shutil.copy2(p, p.with_suffix("." + uuid.uuid4().hex + ".bak.wav"))
                tmp.replace(p)
                if hasattr(job, "created"):
                    job.created(p)
                stats["generated"] += len(text)
                consecutive = 0
                if retry_keys is not None:
                    retry_keys.discard(p)
            except Cancelled:
                raise
            except Exception as e:
                stats["failed"] += 1
                if retry_keys is not None:
                    retry_keys.add(p)
                logging.error("TTS %s %s", backend, type(e).__name__)
                if backend == EDGE and isinstance(e, EdgeError):
                    missing.append(i + 1)
                    consecutive += 1
                    if e.isolated and consecutive < 3:
                        job.report((i + 1) / len(tasks), f"Edge TTS • lỗi dòng {i+1}, tiếp tục câu khác")
                        continue
                    raise ValueError(f"Edge TTS • dòng {i+1}: {e} Đã giữ các câu thành công. Bấm Tạo toàn bộ để tiếp tục câu còn thiếu.") from None
                raise ValueError(
                    f"{backend} • lỗi dòng {i + 1}. {reason(e)}"
                ) from None
            finally:
                if backend == EDGE:
                    stats["retried"] = stats.get("retried", 0) + getattr(engine, "retries", 0) - before
                tmp.unlink(missing_ok=True)
        else:
            stats["cached"] += len(text)
        job.report((i + 1) / len(tasks), f"{i + 1} / {len(tasks)}")
    if missing:
        raise ValueError(f"Edge TTS còn {len(missing)} dòng chưa tạo được: " + ", ".join(map(str, missing[:15])) + ". Đã lưu các câu thành công; bấm Tạo toàn bộ để thử lại. Chưa ghép video khi thiếu âm thanh.")
    return [p for p, _, _ in tasks]

def worker_limit(requested):
    """Conservative RAM guard. Each worker owns an independent ONNX model."""
    available = None
    try:
        if os.name == "nt":
            import ctypes
            class Status(ctypes.Structure):
                _fields_ = [("length",ctypes.c_ulong),("load",ctypes.c_ulong)] + [(n,ctypes.c_ulonglong) for n in ("total","available","page_total","page_available","virtual_total","virtual_available","extended")]
            mem=Status()
            mem.length=ctypes.sizeof(mem)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
                available=mem.available
        else:
            available=os.sysconf("SC_AVPHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")
    except (OSError, ValueError, AttributeError):
        pass
    limit=min(10,requested,os.cpu_count() or 1)
    if available is not None:
        limit=min(limit,max(1,int((available-1024**3)//(1024**3))))
    return max(1,limit)


def generate_parallel(tasks,job,stats,allowed,retry_keys=None):
    """Unique cache paths are processed once, then returned in original cue order."""
    job.check()
    pending={}
    for i,(p,text,opts) in enumerate(tasks):
        if valid(p) or p in pending:
            stats["cached"] += len(text)
        else:
            pending[p]=(i,text,opts)
    if sum(len(t) for _,t,_ in pending.values())>allowed:
        raise ValueError("Bộ nhớ đệm thay đổi. Vui lòng xác nhận lại.")
    if not pending:
        return [p for p,_,_ in tasks]
    workers=min(len(pending),worker_limit(tasks[0][2].get("nano_workers",1)))
    job.tts_slots = workers
    local=threading.local()
    threads=max(1,min(4,(os.cpu_count() or 1)//workers))
    job.report(0,f"VieNeu • {workers} luồng • đang nạp mô hình")
    failures=[]
    first_error=""
    count=0
    def work(p,text,opts):
        job.check()
        if not hasattr(local,"engine"):
            local.engine=Nano(threads=threads)
        job.check()
        tmp=p.with_name(uuid.uuid4().hex+".wav")
        try:
            local.engine.speak(text,opts,tmp)
            if not spoken(tmp, text):
                raise ValueError("Không có âm thanh")
            tmp.replace(p)
            return len(text)
        finally:
            tmp.unlink(missing_ok=True)
    ex=ThreadPoolExecutor(max_workers=workers,thread_name_prefix="vieneu")
    futures={}
    try:
        for p,(i,text,opts) in pending.items():
            job.check()
            futures[ex.submit(work,p,text,opts)]=(p,i)
        for f in as_completed(futures):
            job.check()
            p,i=futures[f]
            try:
                stats["generated"] += f.result()
                if hasattr(job,"created"):
                    job.created(p)
                if retry_keys is not None:
                    retry_keys.discard(p)
            except Cancelled:
                raise
            except Exception as exc:
                stats["failed"] += 1
                failures.append(i+1)
                first_error = first_error or f"dòng {i+1} • {reason(exc)}"
                if retry_keys is not None:
                    retry_keys.add(p)
                logging.error("VieNeu parallel %s",type(exc).__name__)
                if count==len(failures)-1 and len(failures)>=workers:
                    raise ValueError(f"VieNeu • {first_error}. Giảm số luồng hoặc kiểm tra mô hình. Đã giữ cache.")
            count+=1
            job.report(count/len(pending),f"VieNeu • {workers} luồng • {count}/{len(pending)} câu mới")
    finally:
        ex.shutdown(wait=True,cancel_futures=True)
    if failures:
        raise ValueError(f"VieNeu còn {len(failures)} câu lỗi. {first_error}. Đã giữ cache, bấm Tạo toàn bộ để tiếp tục.")
    return [p for p,_,_ in tasks]
