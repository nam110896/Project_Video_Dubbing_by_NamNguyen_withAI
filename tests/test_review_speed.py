from core import local_review as ai, builtin_qwen as q
from core.video_reader import Job, Cancelled
from core.subtitle_processor import cue
from contextlib import contextmanager
import pytest, hashlib


@pytest.fixture
def calls(monkeypatch, tmp_path):
    log = []

    @contextmanager
    def engine(model, job):
        log.append("load")
        yield

    def infer(model, data, job):
        log.append(list(data["duyet"]))
        return {k: "" for k in data["duyet"]}

    monkeypatch.setattr(ai, "CACHE", tmp_path)
    monkeypatch.setattr(q, "engine", engine)
    monkeypatch.setattr(ai, "infer", infer)
    return log


def test_reuse(calls):
    rows = [cue(i, i + 1, "Xin chào bạn") for i in range(204)]
    ai.review_clean(rows, [], q.NAME, Job())
    assert len(calls) == 18
    calls.clear()
    j = Job()
    ai.review_clean(rows, [], q.NAME, j)
    assert calls == [] and j.reused == 204
    rows[4]["text"] = "Đã sửa"
    ai.review_clean(rows, [], q.NAME, j)
    assert j.reused == 192 and len(calls) == 2
    j.force_review = True
    ai.review_clean(rows, [], q.NAME, j)
    assert j.reused == 0


def test_quick(calls):
    rows = [
        cue(0, 1, "Chào bạn"),
        cue(1, 2, "Emsxin lỗi!"),
        cue(2, 3, "Ngon quá."),
        cue(3, 4, "L Ì"),
    ]
    j = Job()
    j.quick = True
    g = ai.review_clean(rows, [], q.NAME, j)
    assert calls == ["load", ["2"]]
    assert g[3][1] is None and g[0][1] is rows[0]
    j.selected_ids = {2}
    g = ai.review_clean(rows, [], q.NAME, j)
    assert calls[-1] == ["3"] and g[3][1] is rows[3]


def test_resume(calls, monkeypatch):
    rows = [cue(i, i + 1, "Xin chào bạn") for i in range(25)]
    j = Job()
    old = ai.infer

    def stop(model, data, job):
        if "13" in data["duyet"]:
            job.cancel()
        return old(model, data, job)

    monkeypatch.setattr(ai, "infer", stop)
    with pytest.raises(Cancelled):
        ai.review_clean(rows, [], q.NAME, j)
    monkeypatch.setattr(ai, "infer", old)
    j = Job()
    ai.review_clean(rows, [], q.NAME, j)
    assert j.reused == 12


def test_warm(monkeypatch, tmp_path):
    path = tmp_path / "fake.gguf"
    path.write_bytes(b"test")
    monkeypatch.setattr(q, "MODEL", path)
    monkeypatch.setattr(q, "SIZE", 4)
    monkeypatch.setattr(q, "SHA", hashlib.sha256(b"test").hexdigest())
    calls = []

    class Server:
        def kill(self):
            calls.append("kill")

        def wait(self):
            pass

        def poll(self):
            return None

        def close(self):
            pass

    def start(job):
        calls.append("load")
        return Server(), Server(), "", q.identity(path)

    monkeypatch.setattr(q, "start", start)
    for i in range(2):
        with q.engine(q.NAME, Job()):
            pass
    q.release()
    assert calls == ["load", "kill"]
    monkeypatch.setattr(q, "verified", None)
    messages = []
    assert q.verify(path, Job(lambda *a: messages.append(a))) and not messages
    path.write_bytes(b"abcd")
    assert not q.verify(path, Job())
