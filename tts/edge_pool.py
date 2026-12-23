"""Bounded speech queue. Only the coordinator edits stats and publishes WAVs."""
import logging
import uuid
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from core.video_reader import Job, Cancelled
from .multi import Edge, EdgeError
from .tts_cache import valid, spoken
from core.feedback14 import reason


def run(tasks, job, stats, allowed, retry_keys, secret=None):
    backend = tasks[0][2]["backend"]
    job.check()
    pending = {}
    for i, (path, text, opts) in enumerate(tasks, 1):
        job.check()
        if path in pending or valid(path):
            stats["cached"] += len(text)
        else:
            pending[path] = (i, text, opts)
    if sum(len(t) for _, t, _ in pending.values()) > allowed:
        raise ValueError("Bộ nhớ đệm thay đổi. Hãy bấm Tạo toàn bộ để tiếp tục.")
    paths = [p for p, _, _ in tasks]
    total = len(pending)
    if not total:
        job.report(1, f"{backend} • đã có đủ âm thanh")
        return paths

    import threading
    local = threading.local()
    options = tasks[0][2]
    workers = min(total, 10, max(1, int(options.get("workers", options.get("edge_workers", 1)))))
    from core.performance18 import current, engine_workers
    workers = engine_workers(backend, current(), workers)
    if backend == "Edge TTS":
        from edge_tts.network import SSL_CTX
        SSL_CTX.load_default_certs()
    if backend == "Piper":
        from .voice_manager import worker_limit
        workers = worker_limit(workers)
    job.tts_slots = workers
    queue = iter(pending.items())
    active = {}
    errors = []
    first_error = ""
    stop = None
    completed = consecutive = 0

    def work(child, engine, text, opts, tmp):
        child.check()
        if backend == "Local API":
            from .compatible import LoopbackSpeech
            engine = LoopbackSpeech(child)
        elif backend != "Edge TTS":
            if not hasattr(local, "engine"):
                from .voice_manager import Local, Azure, Google
                local.engine = Local() if backend == "Piper" else (Azure if backend == "Azure" else Google)(secret)
            engine = local.engine
        child.check()
        engine.speak(text, opts, tmp)
        if not spoken(tmp, text):
            raise EdgeError("Không có âm thanh.", isolated=True)

    pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="tts")
    try:
        while completed < total:
            job.check()
            while not stop and len(active) < workers:
                item = next(queue, None)
                if item is None:
                    break
                path, (i, text, opts) = item
                child = Job()
                engine = None
                if backend == "Edge TTS":
                    engine = Edge(child)
                    engine.certs_loaded = True
                if backend in ("Azure","Google"):
                    stats["requests"] += 1
                    if retry_keys is not None and path in retry_keys:
                        stats["retried"] += 1
                tmp = path.with_name(uuid.uuid4().hex + ".wav")
                future = pool.submit(work, child, engine, text, opts, tmp)
                active[future] = (child, engine, tmp, path, i, text)
            if not active:
                break
            job.report(completed / total, f"{backend} • {len(active)} luồng • {completed}/{total} câu mới")
            done, _ = wait(active, timeout=.2, return_when=FIRST_COMPLETED)
            for future in done:
                job.check()
                child, engine, tmp, path, i, text = active.pop(future)
                retries = getattr(engine,"retries",0)
                stats["retried"] = stats.get("retried", 0) + retries
                if retries:
                    workers = max(1, workers // 2)
                try:
                    future.result()
                    tmp.replace(path)
                    job.created(path)
                    stats["generated"] += len(text)
                    if retry_keys is not None:
                        retry_keys.discard(path)
                    consecutive = 0
                except Cancelled:
                    raise
                except Exception as exc:
                    logging.error("%s line %s: %s", backend, i, type(exc).__name__)
                    stats["failed"] += 1
                    errors.append(i)
                    first_error = first_error or reason(exc)
                    consecutive += 1
                    if retry_keys is not None:
                        retry_keys.add(path)
                    isolated = backend == "Edge TTS" and isinstance(exc, EdgeError) and exc.isolated
                    if not isolated or consecutive >= 3:
                        stop = stop or reason(exc)
                    workers = max(1, workers // 2)
                finally:
                    tmp.unlink(missing_ok=True)
                completed += 1
    finally:
        for child, *_ in active.values():
            child.cancel()
        pool.shutdown(wait=True, cancel_futures=True)
        for future, (_, _, tmp, path, _, text) in active.items():
            try:
                if not future.cancelled() and future.exception() is None:
                    tmp.replace(path)
                    job.created(path)
                    stats["generated"] += len(text)
            except OSError:
                logging.warning("Không lưu được đoạn vừa hoàn tất")
            finally:
                tmp.unlink(missing_ok=True)
    job.check()
    if errors:
        detail = stop or first_error or "Thiếu âm thanh."
        raise ValueError(f"{backend} • lỗi dòng " + ", ".join(map(str, sorted(errors)[:12])) +
                         f". {detail} Đã giữ câu thành công. Còn {total-completed+len(errors)} câu mới. Bấm Tạo toàn bộ để tiếp tục.")
    job.report(1, f"{backend} • đã tạo {total} câu mới")
    return paths
