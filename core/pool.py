"""A small bounded pool for independent FFmpeg jobs. Order of results is irrelevant here."""
import copy
import os
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

LIMIT = 4


def workers():
    """Follow the performance setting; a low-memory machine gets at most two."""
    from .performance18 import current, load, MODES

    choice, cap = load()
    cores = os.cpu_count() or 1
    if choice == MODES[1]:  # Low Memory chosen by the user: one at a time
        return 1
    if choice == MODES[4]:  # Custom
        return max(1, min(cap, cores))
    # current() resolves "Auto Optimize" from installed RAM and cores.
    return max(1, min(2 if current()["mode"] == MODES[1] else LIMIT, cores))


def run(job, items, work, limit, done, tick=None):
    """work(child_job, item) in threads; done(item, result) on the calling thread.

    Only `limit` items are ever in flight. Children share the cancel event, so
    each one stops and kills its own FFmpeg; each owns its own `process`.
    """
    waiting = iter(items)
    running = {}
    pool = ThreadPoolExecutor(max_workers=limit, thread_name_prefix="ffmpeg")

    def submit():
        for item in waiting:
            child = copy.copy(job)
            child.process = None
            child.report = lambda *a: None
            running[pool.submit(work, child, item)] = item
            if len(running) >= limit:
                return

    try:
        job.check()
        submit()
        while running:
            finished, _ = wait(running, timeout=0.2, return_when=FIRST_COMPLETED)
            for future in finished:
                item = running.pop(future)
                done(item, future.result())
            job.check()
            if tick:
                tick()
            submit()
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
